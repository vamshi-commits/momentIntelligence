import os
# pyrefly: ignore [missing-import]
import cv2
# pyrefly: ignore [missing-import]
import numpy as np
import json
import logging
import asyncio
from datetime import datetime
# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession
# pyrefly: ignore [missing-import]
from sqlalchemy import select

from app.core.config import settings
from app.db.models.video import Video, AnalysisReport
from app.ai.pose_extractor import PoseExtractor
from app.ai.angle_calculator import AngleCalculator
from app.ai.movement_analytics import MovementAnalytics
from app.ai.peak_detector import PeakMomentDetector
from app.ai.report_generator import ReportGenerator
from app.ai.visualizer import PoseVisualizer
from app.ai.shot_segmenter import ShotSegmenter
from app.ai.shot_classifier import CricketShotClassifier
from app.ai.shot_verdict import ShotVerdictEngine
from app.ai.object_detector import YOLOObjectDetector
from app.utils.ffmpeg_utils import get_video_info, convert_video_to_mp4

logger = logging.getLogger("analysis_service")

class AnalysisService:
    """
    Coordinator service for AI Movement Analysis pipeline.
    Executes frame-by-frame pose extraction, 3D angle calculation,
    movement scoring, report JSON generation, and video overlay rendering.
    """

    @classmethod
    def process_video_sync(cls, video_id: str, video_path: str, db_session_factory):
        """
        Synchronous worker method intended for background processing tasks.
        """
        asyncio.run(cls._async_process_video(video_id, video_path, db_session_factory))

    @classmethod
    async def _async_process_video(cls, video_id: str, video_path: str, db_session_factory):
        async with db_session_factory() as db:
            result = await db.execute(select(Video).where(Video.id == video_id))
            video = result.scalars().first()
            if not video:
                logger.error(f"Video {video_id} not found in database.")
                return

            try:
                video.status = "PROCESSING"
                await db.commit()

                abs_video_path = os.path.join(settings.MEDIA_DIR, video_path) if not os.path.isabs(video_path) else video_path

                # 1. Video Info
                info = get_video_info(abs_video_path)
                video.fps = info["fps"]
                video.total_frames = info["total_frames"]
                video.duration = info["duration"]
                video.width = info["width"]
                video.height = info["height"]

                # 2. Setup OpenCV Reader & VideoWriter for overlay
                cap = cv2.VideoCapture(abs_video_path)
                overlay_filename = f"overlay_{video_id}.mp4"
                overlay_rel_path = os.path.join("processed", overlay_filename)
                overlay_abs_path = os.path.join(settings.MEDIA_DIR, overlay_rel_path)

                fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                writer = cv2.VideoWriter(
                    overlay_abs_path,
                    fourcc,
                    info["fps"] if info["fps"] > 0 else 30.0,
                    (info["width"], info["height"])
                )

                pose_extractor = PoseExtractor()
                frame_data_list = []
                time_series_angles = []
                frame_gray_diffs = []
                last_valid_landmarks = None
                last_valid_angles = None
                prev_gray = None

                # Pass 1: Extract Pose Landmarks & Joint Angles per frame (with Forward-Fill Interpolation)
                frame_idx = 0
                while cap.isOpened():
                    ret, frame_bgr = cap.read()
                    if not ret or frame_bgr is None:
                        break

                    frame_idx += 1
                    timestamp_sec = round(frame_idx / (info["fps"] if info["fps"] > 0 else 30.0), 3)

                    # Cheap grayscale intensity diff (used later for swing-phase segmentation)
                    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
                    frame_gray_diffs.append(0.0 if prev_gray is None else float(np.mean(cv2.absdiff(gray, prev_gray))))
                    prev_gray = gray

                    pose_result = pose_extractor.process_frame(frame_bgr)
                    if pose_result:
                        landmarks_2d = pose_result["landmarks_2d"]
                        landmarks_3d = pose_result["landmarks_3d"]
                        angles = AngleCalculator.compute_joint_angles(landmarks_3d)
                        last_valid_landmarks = landmarks_2d
                        last_valid_angles = angles
                    elif last_valid_landmarks and last_valid_angles:
                        # Forward-fill missing motion blur frames to keep posture visualizer 100% continuous
                        landmarks_2d = last_valid_landmarks
                        angles = last_valid_angles
                    else:
                        landmarks_2d = None
                        angles = None

                    if landmarks_2d and angles:
                        frame_entry = {
                            "frame": frame_idx,
                            "timestamp_sec": timestamp_sec,
                            "angles": angles,
                            "landmarks_2d": landmarks_2d,
                            # Distinguishes a real per-frame pose detection from a
                            # forward-filled one, used to gauge verdict confidence.
                            "pose_detected": bool(pose_result)
                        }
                        frame_data_list.append(frame_entry)

                        time_series_entry = {
                            "frame": frame_idx,
                            "timestamp_sec": timestamp_sec,
                            **angles
                        }
                        time_series_angles.append(time_series_entry)

                pose_extractor.close()

                # Calculate Movement Analytics, Scores, & Phase Segmentation
                analytics = MovementAnalytics.calculate_metrics(frame_data_list)
                movement_phases = analytics.get("movement_phases", [])
                peak_frame_idx = analytics.get("peak_frame_idx", 0)
                data_dict = {f["frame"]: f for f in frame_data_list}

                # AI Coach Shot Verdict (CRICKET profile only): detect the exact
                # bat-ball impact frame(s) and judge each shot GOOD / AVERAGE / BAD
                # from technique deviations + swing-plane execution consistency.
                # Supports net-session videos with multiple deliveries — each
                # detected contact peak is scored independently.
                movement_profile = getattr(video, "movement_profile", "GENERAL")
                batting_stance = getattr(video, "batting_stance", "AUTO") or "AUTO"
                shot_phases = None
                shot_classification = None
                impact_frame_idx = None
                verdict_data = None
                shots_data = []
                impact_frames_map = {}

                def _track_objects_in_window(window_lo: int, window_hi: int):
                    """Cheap re-seek ball + bat tracking scoped to a single shot's
                    contact window (instead of tracking across the whole clip)."""
                    ball_positions = {}
                    bat_positions = {}
                    try:
                        tracker = YOLOObjectDetector()
                        cap.set(cv2.CAP_PROP_POS_FRAMES, window_lo)
                        for raw_idx in range(window_lo, window_hi + 1):
                            ret_w, w_frame = cap.read()
                            if not ret_w or w_frame is None:
                                break
                            frame_num = raw_idx + 1
                            w_data = data_dict.get(frame_num)
                            dets = tracker.detect_objects(
                                w_frame,
                                landmarks_2d=w_data.get("landmarks_2d") if w_data else None
                            )
                            ball_det = next((d for d in dets if d["label"] == "BALL"), None)
                            if ball_det:
                                bx1, by1, bx2, by2 = ball_det["box"]
                                ball_positions[frame_num] = ((bx1 + bx2) // 2, (by1 + by2) // 2)
                            bat_det = next((d for d in dets if d["label"] == "BAT"), None)
                            if bat_det:
                                tx1, ty1, tx2, ty2 = bat_det["box"]
                                bat_positions[frame_num] = ((tx1 + tx2) // 2, (ty1 + ty2) // 2)
                    except Exception as track_err:
                        logger.warning(f"Object tracking during impact-window scan skipped: {track_err}")
                    return ball_positions, bat_positions

                if movement_profile == "CRICKET" and frame_data_list:
                    all_shot_phases = ShotSegmenter.segment_multiple(frame_gray_diffs)

                    for shot_phases_candidate in all_shot_phases:
                        stance_start, _ = shot_phases_candidate.get("stance", (0, 0))
                        _, followthrough_end = shot_phases_candidate.get("followthrough", (0, 0))
                        window_lo_frame = max(1, stance_start)
                        window_hi_frame = followthrough_end + 1

                        shot_frame_data = [
                            f for f in frame_data_list
                            if window_lo_frame <= f["frame"] <= window_hi_frame
                        ]
                        if not shot_frame_data:
                            continue

                        shot_time_series = [
                            {"frame": f["frame"], "timestamp_sec": f["timestamp_sec"], **f["angles"]}
                            for f in shot_frame_data
                        ]
                        shot_classification_candidate = CricketShotClassifier.classify_shot(shot_time_series)

                        contact_start, contact_end = shot_phases_candidate.get("contact", (0, 0))
                        window_lo = max(0, contact_start - 3)
                        window_hi = min(info["total_frames"] - 1, contact_end + 3)
                        ball_positions_by_frame, bat_positions_by_frame = _track_objects_in_window(window_lo, window_hi)

                        shot_impact_frame_idx = ShotSegmenter.detect_impact_frame(
                            shot_frame_data, shot_phases_candidate, ball_positions_by_frame, bat_positions_by_frame
                        )

                        shot_verdict_data = ShotVerdictEngine.evaluate(
                            frame_data_list=shot_frame_data,
                            phases=shot_phases_candidate,
                            impact_frame_idx=shot_impact_frame_idx,
                            shot_classification=shot_classification_candidate,
                            analytics_scores=analytics,
                            ball_positions_by_frame=ball_positions_by_frame,
                            batting_stance=batting_stance,
                        )

                        shots_data.append(shot_verdict_data)
                        impact_frames_map[shot_impact_frame_idx] = shot_verdict_data

                    if shots_data:
                        # Keep the singular fields populated with the first/best
                        # shot so anything reading the old single-shot shape works.
                        verdict_data = shots_data[0]
                        shot_phases = all_shot_phases[0] if all_shot_phases else None
                        shot_classification = CricketShotClassifier.classify_shot(time_series_angles)
                        impact_frame_idx = verdict_data["impact_frame"]

                # Pass 2: Render Annotated Video Overlay & Save Snapshots
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                frame_idx = 0

                while cap.isOpened():
                    ret, frame_bgr = cap.read()
                    if not ret or frame_bgr is None:
                        break

                    last_frame_bgr = frame_bgr.copy()

                    frame_idx += 1
                    f_data = data_dict.get(frame_idx)
                    p_name = movement_phases[frame_idx - 1] if frame_idx - 1 < len(movement_phases) else "EXECUTION"
                    is_peak = (frame_idx == peak_frame_idx + 1)
                    current_shot_verdict = impact_frames_map.get(frame_idx)
                    is_impact = current_shot_verdict is not None

                    if f_data:
                        detector = YOLOObjectDetector()
                        detections = detector.detect_objects(frame_bgr, landmarks_2d=f_data.get("landmarks_2d"))

                        overlay_frame = PoseVisualizer.draw_pose_overlay(
                            frame=frame_bgr,
                            landmarks_2d=f_data["landmarks_2d"],
                            angles=f_data["angles"],
                            frame_idx=frame_idx,
                            total_frames=info["total_frames"],
                            fps=info["fps"],
                            phase_name=p_name,
                            is_peak_frame=is_peak,
                            detections=detections
                        )

                        # AI Coach Verdict Badge + Estimated Shot Direction Protractor,
                        # burned in on each detected shot's own bat-ball impact frame
                        if is_impact:
                            overlay_frame = PoseVisualizer.draw_shot_verdict_badge(overlay_frame, current_shot_verdict)
                            protractor_origin = PoseVisualizer.get_protractor_origin(f_data["landmarks_2d"], frame_bgr.shape)
                            overlay_frame = PoseVisualizer.draw_shot_direction_protractor(
                                overlay_frame,
                                current_shot_verdict["shot_direction_deg"],
                                protractor_origin,
                                current_shot_verdict.get("shot_direction_label"),
                            )

                        # Smooth 0.5x Slow-Motion Replay (Write each frame 2 times for half-speed slow-motion analysis)
                        if is_peak or is_impact:
                            for _ in range(45): # ~1.5s freeze pause hold
                                writer.write(overlay_frame)
                        else:
                            writer.write(overlay_frame)
                            writer.write(overlay_frame)
                    else:
                        writer.write(frame_bgr)
                        writer.write(frame_bgr)

                # Append 3-Second Correct Shot Guidance Model Replay at end of video (45 frames)
                rep_idx = len(frame_data_list) // 2 if frame_data_list else 0
                rep_landmarks = frame_data_list[rep_idx].get("landmarks_2d", []) if frame_data_list else []

                if rep_landmarks and 'last_frame_bgr' in locals():
                    guidance_frame = PoseVisualizer.draw_corrective_guidance_model(
                        frame=last_frame_bgr,
                        landmarks_2d=rep_landmarks,
                        fps=info["fps"]
                    )
                    for _ in range(45):
                        writer.write(guidance_frame)

                cap.release()
                writer.release()

                import time
                time.sleep(0.3)

                # Re-encode overlay with FFmpeg to H.264 (yuv420p / avc1) for mobile Android & web playback
                temp_converted = overlay_abs_path + ".h264.mp4"
                if convert_video_to_mp4(overlay_abs_path, temp_converted):
                    for attempt in range(5):
                        try:
                            if os.path.exists(overlay_abs_path):
                                os.remove(overlay_abs_path)
                            os.rename(temp_converted, overlay_abs_path)
                            break
                        except Exception as err:
                            time.sleep(0.3)

                # 4. Generate JSON Report
                video_meta = {
                    "video_id": video_id,
                    "filename": video.original_filename,
                    "duration_sec": video.duration,
                    "total_frames": video.total_frames,
                    "fps": video.fps,
                    "resolution": f"{video.width}x{video.height}"
                }
                rep_idx = len(frame_data_list) // 2 if frame_data_list else 0
                representative_landmarks = frame_data_list[rep_idx].get("landmarks_2d", []) if frame_data_list else []

                report_json = ReportGenerator.generate_report(
                    video_meta,
                    time_series_angles,
                    analytics,
                    landmark_positions=representative_landmarks,
                    movement_profile=movement_profile,
                    shot_verdict=verdict_data,
                    shots=shots_data
                )

                # 5. Save Analysis Report to DB
                analysis = AnalysisReport(
                    video_id=video_id,
                    overlay_video_path=overlay_rel_path,
                    stability_score=analytics["stability_score"],
                    balance_score=analytics["balance_score"],
                    symmetry_score=analytics["symmetry_score"],
                    mobility_score=analytics["mobility_score"],
                    overall_score=analytics["overall_score"],
                    report_json=report_json
                )
                db.add(analysis)

                video.status = "COMPLETED"
                await db.commit()
                logger.info(f"Successfully completed video analysis for video {video_id}")

            except Exception as e:
                logger.exception(f"Error processing video {video_id}: {str(e)}")
                video.status = "FAILED"
                video.error_message = str(e)
                await db.commit()

analysis_service = AnalysisService()
