import os
# pyrefly: ignore [missing-import]
import cv2
# pyrefly: ignore [missing-import]
import numpy as np
import json
from app.ai.pose_extractor import PoseExtractor
from app.ai.angle_calculator import AngleCalculator
from app.ai.movement_analytics import MovementAnalytics
from app.ai.report_generator import ReportGenerator
from app.ai.visualizer import PoseVisualizer

def generate_synthetic_video(filename="sample_movement.mp4", duration_sec=3, fps=30):
    height, width = 480, 640
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(filename, fourcc, fps, (width, height))

    total_frames = duration_sec * fps
    for frame_idx in range(total_frames):
        # Create dark background frame
        frame = np.zeros((height, width, 3), dtype=np.uint8) + 20

        # Draw moving stick figure simulating squat / movement
        t = frame_idx / fps
        squat_y = int(np.sin(t * 3) * 30)

        head = (320, 140 + squat_y)
        shoulder_l = (270, 200 + squat_y)
        shoulder_r = (370, 200 + squat_y)
        hip_l = (280, 310 + squat_y)
        hip_r = (360, 310 + squat_y)
        knee_l = (270 + int(np.sin(t * 3) * 15), 390)
        knee_r = (370 - int(np.sin(t * 3) * 15), 390)
        ankle_l = (270, 450)
        ankle_r = (370, 450)

        # Draw figure
        cv2.circle(frame, head, 25, (255, 255, 255), -1)
        for pt1, pt2 in [
            (head, (320, 200 + squat_y)),
            (shoulder_l, shoulder_r),
            (shoulder_l, hip_l), (shoulder_r, hip_r),
            (hip_l, hip_r),
            (hip_l, knee_l), (knee_l, ankle_l),
            (hip_r, knee_r), (knee_r, ankle_r)
        ]:
            cv2.line(frame, pt1, pt2, (200, 200, 200), 4)

        out.write(frame)

    out.release()
    print(f"Generated sample video: {filename}")
    return filename

def run_e2e_test():
    video_path = generate_synthetic_video()
    cap = cv2.VideoCapture(video_path)

    pose_extractor = PoseExtractor()
    frame_data_list = []
    time_series_angles = []

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 90

    frame_idx = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame_idx += 1
        timestamp_sec = round(frame_idx / fps, 3)

        pose_result = pose_extractor.process_frame(frame)
        if pose_result:
            angles = AngleCalculator.compute_joint_angles(pose_result["landmarks_3d"])
            frame_data_list.append({
                "frame": frame_idx,
                "timestamp_sec": timestamp_sec,
                "angles": angles,
                "landmarks_2d": pose_result["landmarks_2d"]
            })
            time_series_angles.append({"frame": frame_idx, "timestamp_sec": timestamp_sec, **angles})

    cap.release()
    pose_extractor.close()

    analytics = MovementAnalytics.calculate_metrics(frame_data_list)
    video_meta = {"video_id": "test_sample_01", "filename": "sample_movement.mp4", "duration_sec": 3.0, "total_frames": total_frames, "fps": fps, "resolution": "640x480"}
    report = ReportGenerator.generate_report(video_meta, time_series_angles, analytics)

    print("\n==========================================")
    print("      AI MOVEMENT ANALYSIS REPORT        ")
    print("==========================================")
    print(f"Overall Score:  {analytics['overall_score']}/100")
    print(f"Stability:      {analytics['stability_score']}/100")
    print(f"Balance:        {analytics['balance_score']}/100")
    print(f"Symmetry:       {analytics['symmetry_score']}/100")
    print(f"Mobility:       {analytics['mobility_score']}/100")
    print("\nSummary:\n", report["summary"])
    print("\nObservations:\n", json.dumps(report["observations"], indent=2))
    print("\nRecommendations:\n", json.dumps(report["recommendations"], indent=2))
    print("==========================================")

    if os.path.exists(video_path):
        os.remove(video_path)

if __name__ == "__main__":
    run_e2e_test()
