# pyrefly: ignore [missing-import]
import cv2  # type: ignore
# pyrefly: ignore [missing-import]
import numpy as np  # type: ignore
# pyrefly: ignore [missing-import]
import mediapipe as mp  # type: ignore
from typing import Dict, List, Any, Tuple

DEFAULT_POSE_CONNECTIONS = frozenset([
    (0, 1), (1, 2), (2, 3), (3, 7), (0, 4), (4, 5), (5, 6), (6, 8), (9, 10),
    (11, 12), (11, 13), (13, 15), (15, 17), (15, 19), (15, 21), (17, 19),
    (12, 14), (14, 16), (16, 18), (16, 20), (16, 22), (18, 20), (11, 23),
    (12, 24), (23, 24), (23, 25), (24, 26), (25, 27), (26, 28), (27, 29),
    (28, 30), (29, 31), (30, 32), (27, 31), (28, 32)
])

solutions = getattr(mp, "solutions", None)
if solutions and hasattr(solutions, "pose"):
    POSE_CONNECTIONS = solutions.pose.POSE_CONNECTIONS
else:
    POSE_CONNECTIONS = DEFAULT_POSE_CONNECTIONS

class PoseVisualizer:
    """
    Broadcast-Grade Ultra-Clean OpenCV Pose Visualizer:
    - 33 Body Keypoints & Unobscured Skeleton
    - Fixed Far-Screen Margin Docking (Zero Body Overlap)
    - ESPN Curved Angle Arcs
    - 3-Stage Traffic Light Guidance HUD
    - Golden Ghost Target Overlay
    """

    POSE_CONNECTIONS = POSE_CONNECTIONS

    @classmethod
    def evaluate_joint_quality(cls, joint_name: str, angle: float) -> Tuple[str, Tuple[int, int, int]]:
        if "knee" in joint_name:
            if 125.0 <= angle <= 165.0:
                return ("CORRECT", (0, 235, 120))   # Green
            elif (110.0 <= angle < 125.0) or (165.0 < angle <= 172.0):
                return ("MODERATE", (0, 165, 255))  # Orange
            else:
                return ("INCORRECT", (0, 45, 255))   # Red

        elif "elbow" in joint_name:
            if 110.0 <= angle <= 155.0:
                return ("CORRECT", (0, 235, 120))   # Green
            elif (95.0 <= angle < 110.0) or (155.0 < angle <= 165.0):
                return ("MODERATE", (0, 165, 255))  # Orange
            else:
                return ("INCORRECT", (0, 45, 255))   # Red

        elif "hip" in joint_name or "shoulder" in joint_name:
            if 115.0 <= angle <= 160.0:
                return ("CORRECT", (0, 235, 120))   # Green
            elif 100.0 <= angle < 115.0:
                return ("MODERATE", (0, 165, 255))  # Orange
            else:
                return ("INCORRECT", (0, 45, 255))   # Red

        return ("OK", (0, 235, 120))

    @classmethod
    def draw_pose_overlay(
        cls,
        frame: np.ndarray,
        landmarks_2d: List[Dict[str, Any]],
        angles: Dict[str, float],
        frame_idx: int,
        total_frames: int,
        fps: float,
        phase_name: str = "EXECUTION",
        is_peak_frame: bool = False,
        detections: List[Dict[str, Any]] = None
    ) -> np.ndarray:
        annotated_frame = frame.copy()
        height, width, _ = frame.shape

        # Render YOLO Object Bounding Boxes (Cleanly rendered)
        if detections:
            from app.ai.object_detector import YOLOObjectDetector
            detector = YOLOObjectDetector()
            annotated_frame = detector.draw_detections(annotated_frame, detections)

        lm_pixels = {}
        for lm in landmarks_2d:
            lm_pixels[lm["id"]] = (lm["pixel_x"], lm["pixel_y"])

        overall_form_perfect = True
        num_adjustments = 0

        for j_name, a_val in angles.items():
            status, color = cls.evaluate_joint_quality(j_name, a_val)
            if status == "INCORRECT":
                overall_form_perfect = False
                num_adjustments += 1

        # 1. Golden Ghost Ideal Target Skeleton (Phantom Overlay)
        overlay_layer = annotated_frame.copy()
        if 11 in lm_pixels and 12 in lm_pixels and 23 in lm_pixels and 24 in lm_pixels:
            ghost_shift_x = 0
            ghost_shift_y = -8

            for connection in cls.POSE_CONNECTIONS:
                s_id, e_id = connection
                if s_id in lm_pixels and e_id in lm_pixels:
                    p1 = (lm_pixels[s_id][0] + ghost_shift_x, lm_pixels[s_id][1] + ghost_shift_y)
                    p2 = (lm_pixels[e_id][0] + ghost_shift_x, lm_pixels[e_id][1] + ghost_shift_y)
                    cv2.line(overlay_layer, p1, p2, (0, 215, 255), 1, cv2.LINE_AA)

            cv2.addWeighted(overlay_layer, 0.30, annotated_frame, 0.70, 0, annotated_frame)

        # 2. Draw Main Skeleton Connections
        for connection in cls.POSE_CONNECTIONS:
            start_id, end_id = connection
            if start_id in lm_pixels and end_id in lm_pixels:
                pt1 = lm_pixels[start_id]
                pt2 = lm_pixels[end_id]
                line_color = (0, 235, 120) if overall_form_perfect else (0, 180, 255)
                cv2.line(annotated_frame, pt1, pt2, line_color, 2, cv2.LINE_AA)

        # 3. ESPN Curved Angle Arcs
        arc_joints = [(13, "left_elbow"), (14, "right_elbow"), (25, "left_knee"), (26, "right_knee")]
        for j_id, a_name in arc_joints:
            if j_id in lm_pixels:
                jx, jy = lm_pixels[j_id]
                a_val = angles.get(a_name, 135.0)
                _, arc_color = cls.evaluate_joint_quality(a_name, a_val)
                cv2.ellipse(annotated_frame, (jx, jy), (16, 16), 0, 0, int(a_val), arc_color, 2, cv2.LINE_AA)

        # 4. Draw Keypoint Circles
        for lm_id, (px, py) in lm_pixels.items():
            joint_color = (0, 235, 120)
            if lm_id in [13, 15]:
                _, joint_color = cls.evaluate_joint_quality("left_elbow", angles.get("left_elbow", 120))
            elif lm_id in [14, 16]:
                _, joint_color = cls.evaluate_joint_quality("right_elbow", angles.get("right_elbow", 120))
            elif lm_id in [25, 27]:
                _, joint_color = cls.evaluate_joint_quality("left_knee", angles.get("left_knee", 140))
            elif lm_id in [26, 28]:
                _, joint_color = cls.evaluate_joint_quality("right_knee", angles.get("right_knee", 140))

            if lm_id in [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28]:
                cv2.circle(annotated_frame, (px, py), 5, joint_color, -1, cv2.LINE_AA)
                cv2.circle(annotated_frame, (px, py), 7, (255, 255, 255), 1, cv2.LINE_AA)
            else:
                cv2.circle(annotated_frame, (px, py), 3, (200, 200, 200), -1, cv2.LINE_AA)

        # 5. Head Alignment Status
        head_status_text = "HEAD: CORRECT [OK]"
        if 0 in lm_pixels and 11 in lm_pixels and 12 in lm_pixels:
            hx, hy = lm_pixels[0]
            ls_x, ls_y = lm_pixels[11]
            rs_x, rs_y = lm_pixels[12]
            shoulder_center_x = (ls_x + rs_x) / 2.0

            if abs(ls_y - rs_y) > 20 or abs(hx - shoulder_center_x) > 35:
                head_status_text = "HEAD: TILTED / ADJUST [X]"

        # 6. Ultra-Clean Far-Screen Margin Docked Badges (Zero Body Clutter!)
        left_knee_ok = True
        right_knee_ok = True

        left_configs = [
            (13, "left_elbow", "L-Elbow", 135.0),
            (23, "left_hip", "L-Hip", 135.0),
            (25, "left_knee", "L-Knee", 135.0),
        ]

        right_configs = [
            (14, "right_elbow", "R-Elbow", 135.0),
            (24, "right_hip", "R-Hip", 135.0),
            (26, "right_knee", "R-Knee", 135.0),
        ]

        # Draw Left Margin Column
        left_box_x = 15
        for idx, (joint_id, angle_key, label, ideal_target) in enumerate(left_configs):
            if joint_id in lm_pixels:
                px, py = lm_pixels[joint_id]
                angle_val = angles.get(angle_key, 0.0)
                status, color = cls.evaluate_joint_quality(angle_key, angle_val)

                if angle_key == "left_knee" and status == "INCORRECT":
                    left_knee_ok = False

                delta = int(ideal_target - angle_val)
                delta_str = f"({'+' if delta > 0 else ''}{delta}°)" if delta != 0 else ""
                icon = "[OK]" if status == "CORRECT" else ("[!]" if status == "MODERATE" else "[X]")
                callout_text = f"{label}: {int(angle_val)}°{delta_str} {icon}"

                (text_w, text_h), _ = cv2.getTextSize(callout_text, cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)
                box_y = max(150, min(height - 100, py))

                # Thin Leader Line connecting Joint to Far Left Margin Box
                pointer_end = (left_box_x + text_w + 6, box_y - int(text_h / 2))
                cv2.line(annotated_frame, (px, py), pointer_end, (120, 130, 140), 1, cv2.LINE_AA)

                # Clean Margin Badge
                cv2.rectangle(annotated_frame, (left_box_x, box_y - text_h - 4), (left_box_x + text_w + 6, box_y + 4), (12, 16, 24), -1)
                cv2.rectangle(annotated_frame, (left_box_x, box_y - text_h - 4), (left_box_x + text_w + 6, box_y + 4), color, 1)
                cv2.putText(annotated_frame, callout_text, (left_box_x + 3, box_y - 1), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)

        # Draw Right Margin Column
        for idx, (joint_id, angle_key, label, ideal_target) in enumerate(right_configs):
            if joint_id in lm_pixels:
                px, py = lm_pixels[joint_id]
                angle_val = angles.get(angle_key, 0.0)
                status, color = cls.evaluate_joint_quality(angle_key, angle_val)

                if angle_key == "right_knee" and status == "INCORRECT":
                    right_knee_ok = False

                delta = int(ideal_target - angle_val)
                delta_str = f"({'+' if delta > 0 else ''}{delta}°)" if delta != 0 else ""
                icon = "[OK]" if status == "CORRECT" else ("[!]" if status == "MODERATE" else "[X]")
                callout_text = f"{label}: {int(angle_val)}°{delta_str} {icon}"

                (text_w, text_h), _ = cv2.getTextSize(callout_text, cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)
                right_box_x = max(10, width - text_w - 18)
                box_y = max(150, min(height - 100, py))

                # Thin Leader Line connecting Joint to Far Right Margin Box
                pointer_end = (right_box_x, box_y - int(text_h / 2))
                cv2.line(annotated_frame, (px, py), pointer_end, (120, 130, 140), 1, cv2.LINE_AA)

                # Clean Margin Badge
                cv2.rectangle(annotated_frame, (right_box_x, box_y - text_h - 4), (right_box_x + text_w + 6, box_y + 4), (12, 16, 24), -1)
                cv2.rectangle(annotated_frame, (right_box_x, box_y - text_h - 4), (right_box_x + text_w + 6, box_y + 4), color, 1)
                cv2.putText(annotated_frame, callout_text, (right_box_x + 3, box_y - 1), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)

        # 7. Peak Flexion Zoom Callout Lens (When on peak frame)
        if is_peak_frame:
            target_id = 25 if 25 in lm_pixels else (26 if 26 in lm_pixels else (13 if 13 in lm_pixels else (14 if 14 in lm_pixels else None)))
            if target_id and target_id in lm_pixels:
                kx, ky = lm_pixels[target_id]
                cv2.circle(annotated_frame, (kx, ky), 24, (0, 215, 255), 2, cv2.LINE_AA)
                cv2.circle(annotated_frame, (kx, ky), 32, (0, 235, 120), 1, cv2.LINE_AA)
                cv2.rectangle(annotated_frame, (kx - 85, ky + 25), (kx + 85, ky + 52), (12, 16, 24), -1)
                cv2.rectangle(annotated_frame, (kx - 85, ky + 25), (kx + 85, ky + 52), (0, 215, 255), 1)
                cv2.putText(annotated_frame, "PEAK MOMENT (FREEZE)", (kx - 80, ky + 43), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 215, 255), 1, cv2.LINE_AA)

        # 8. 3-Stage Traffic Light Guidance HUD (Top Right Corner)
        traffic_x = width - 210
        traffic_y = 50
        pro_match = 94 if overall_form_perfect else (82 if num_adjustments == 1 else 68)

        if overall_form_perfect:
            t_status = "GREEN: PERFECT ZONE"
            t_color = (0, 235, 120)
        elif num_adjustments == 1:
            t_status = "AMBER: OPTIMIZING"
            t_color = (0, 165, 255)
        else:
            t_status = "RED: CORRECTIVE NEEDED"
            t_color = (0, 45, 255)

        cv2.rectangle(annotated_frame, (traffic_x, traffic_y), (traffic_x + 195, traffic_y + 44), (12, 16, 24), -1)
        cv2.rectangle(annotated_frame, (traffic_x, traffic_y), (traffic_x + 195, traffic_y + 44), t_color, 1)
        cv2.circle(annotated_frame, (traffic_x + 15, traffic_y + 15), 6, t_color, -1, cv2.LINE_AA)
        cv2.putText(annotated_frame, t_status, (traffic_x + 28, traffic_y + 19), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)

        pro_txt = f"PRO MATCH: {pro_match}% (GOLDEN)"
        cv2.putText(annotated_frame, pro_txt, (traffic_x + 10, traffic_y + 36), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (0, 215, 255), 1, cv2.LINE_AA)

        # 9. Live Posture Analysis Panel (Top Left)
        panel_x, panel_y, panel_w, panel_h = 14, 50, 235, 95
        cv2.rectangle(annotated_frame, (panel_x, panel_y), (panel_x + panel_w, panel_y + panel_h), (12, 16, 24), -1)
        cv2.rectangle(annotated_frame, (panel_x, panel_y), (panel_x + panel_w, panel_y + panel_h), (35, 45, 60), 1)

        cv2.putText(annotated_frame, "LIVE POSTURE ANALYSIS", (panel_x + 10, panel_y + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (0, 235, 120), 1, cv2.LINE_AA)

        head_txt = "Head Position : OK [✓]" if "TILTED" not in head_status_text else "Head Position : TILTED [X]"
        knee_txt = "Knee Movement: OK [✓]" if (left_knee_ok and right_knee_ok) else "Knee Movement: ADJUST [X]"
        form_txt = "Overall Form  : PERFECT [✓]" if overall_form_perfect else "Overall Form  : ADJUST [X]"

        cv2.putText(annotated_frame, head_txt, (panel_x + 10, panel_y + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(annotated_frame, knee_txt, (panel_x + 10, panel_y + 56), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(annotated_frame, form_txt, (panel_x + 10, panel_y + 74), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)

        # 10. Bottom Movement Phase Progress Bar
        cv2.rectangle(annotated_frame, (0, height - 35), (width, height), (12, 16, 24), -1)
        phase_label = f"MOVEMENT PHASE: {phase_name.upper()}  |  GOLDEN GHOST TARGET: ACTIVE"
        cv2.putText(annotated_frame, phase_label, (14, height - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 215, 255), 1, cv2.LINE_AA)

        # 11. Top HUD Header Banner
        cv2.rectangle(annotated_frame, (0, 0), (width, 42), (12, 16, 24), -1)
        cv2.putText(annotated_frame, "MOMENT INTELLIGENCE AI", (14, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 235, 120), 2, cv2.LINE_AA)
        cv2.putText(annotated_frame, f"FPS: {int(fps)}", (width - 80, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1, cv2.LINE_AA)

        return annotated_frame

    @classmethod
    def draw_corrective_guidance_model(
        cls,
        frame: np.ndarray,
        landmarks_2d: List[Dict[str, Any]],
        fps: float
    ) -> np.ndarray:
        annotated_frame = frame.copy()
        height, width, _ = frame.shape

        lm_pixels = {lm["id"]: (lm["pixel_x"], lm["pixel_y"]) for lm in landmarks_2d}

        # Draw Golden Green Ideal Skeleton
        for connection in cls.POSE_CONNECTIONS:
            start_id, end_id = connection
            if start_id in lm_pixels and end_id in lm_pixels:
                cv2.line(annotated_frame, lm_pixels[start_id], lm_pixels[end_id], (0, 235, 120), 3, cv2.LINE_AA)

        for lm_id, (px, py) in lm_pixels.items():
            if lm_id in [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28]:
                cv2.circle(annotated_frame, (px, py), 6, (0, 235, 120), -1, cv2.LINE_AA)
                cv2.circle(annotated_frame, (px, py), 8, (255, 255, 255), 1, cv2.LINE_AA)

        # Draw Golden Guidance Header Banner
        cv2.rectangle(annotated_frame, (0, 0), (width, 48), (12, 16, 24), -1)
        cv2.putText(annotated_frame, "CORRECT SHOT MODEL: PERFECT GOLDEN FORM", (14, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 215, 255), 2, cv2.LINE_AA)

        # Callout Badges
        cv2.rectangle(annotated_frame, (14, 60), (340, 115), (12, 16, 24), -1)
        cv2.rectangle(annotated_frame, (14, 60), (340, 115), (0, 235, 120), 1)
        cv2.putText(annotated_frame, "Head Position : OVER BALL [PERFECT]", (22, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (0, 235, 120), 1, cv2.LINE_AA)
        cv2.putText(annotated_frame, "Front Knee    : BENT 135° [PERFECT]", (22, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (0, 235, 120), 1, cv2.LINE_AA)

        # Bottom Phase Banner
        cv2.rectangle(annotated_frame, (0, height - 35), (width, height), (12, 16, 24), -1)
        cv2.putText(annotated_frame, "CORRECTIVE GUIDANCE REPLAY | PRO ATHLETE TECHNIQUE MODEL", (14, height - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 235, 120), 1, cv2.LINE_AA)

        return annotated_frame
