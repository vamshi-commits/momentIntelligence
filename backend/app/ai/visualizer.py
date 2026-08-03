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
    Advanced OpenCV Pose Visualizer rendering:
    - 33 Body Keypoints & Skeleton Connections
    - Golden Ghost Ideal Target Skeleton Overlay
    - Direct Head & Knee Correctness Badges
    - AR Parking-Guideline Direction Arrows
    - Bottom Movement Phase Progress Bar
    - Peak Flexion Zoom Callout Lens
    """

    POSE_CONNECTIONS = POSE_CONNECTIONS

    @classmethod
    def evaluate_joint_quality(cls, joint_name: str, angle: float) -> Tuple[str, Tuple[int, int, int]]:
        if "knee" in joint_name:
            if 85.0 <= angle <= 175.0:
                return ("CORRECT", (0, 235, 120))  # Green
            elif 70.0 <= angle < 85.0:
                return ("MODERATE", (0, 165, 255)) # Orange
            else:
                return ("INCORRECT", (0, 45, 255))  # Red

        elif "elbow" in joint_name:
            if 90.0 <= angle <= 170.0:
                return ("CORRECT", (0, 235, 120))
            elif 70.0 <= angle < 90.0:
                return ("MODERATE", (0, 165, 255))
            else:
                return ("INCORRECT", (0, 45, 255))

        elif "hip" in joint_name or "shoulder" in joint_name:
            if 75.0 <= angle <= 175.0:
                return ("CORRECT", (0, 235, 120))
            else:
                return ("INCORRECT", (0, 45, 255))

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
        is_peak_frame: bool = False
    ) -> np.ndarray:
        annotated_frame = frame.copy()
        height, width, _ = frame.shape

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

        # 1. Draw Golden Ghost Ideal Target Skeleton Overlay (Phantom Reference)
        overlay_layer = annotated_frame.copy()
        if 11 in lm_pixels and 12 in lm_pixels and 23 in lm_pixels and 24 in lm_pixels:
            ghost_shift_x = 0
            ghost_shift_y = -8

            for connection in cls.POSE_CONNECTIONS:
                s_id, e_id = connection
                if s_id in lm_pixels and e_id in lm_pixels:
                    p1 = (lm_pixels[s_id][0] + ghost_shift_x, lm_pixels[s_id][1] + ghost_shift_y)
                    p2 = (lm_pixels[e_id][0] + ghost_shift_x, lm_pixels[e_id][1] + ghost_shift_y)
                    cv2.line(overlay_layer, p1, p2, (0, 215, 255), 1, cv2.LINE_AA) # Gold

            # Blend Ghost Layer with original frame (30% opacity)
            cv2.addWeighted(overlay_layer, 0.35, annotated_frame, 0.65, 0, annotated_frame)

        # 2. Draw Skeleton Connections
        for connection in cls.POSE_CONNECTIONS:
            start_id, end_id = connection
            if start_id in lm_pixels and end_id in lm_pixels:
                pt1 = lm_pixels[start_id]
                pt2 = lm_pixels[end_id]
                line_color = (0, 235, 120) if overall_form_perfect else (0, 180, 255)
                cv2.line(annotated_frame, pt1, pt2, line_color, 2, cv2.LINE_AA)

        # 3. Draw Keypoint Circles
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
                cv2.circle(annotated_frame, (px, py), 7, joint_color, -1, cv2.LINE_AA)
                cv2.circle(annotated_frame, (px, py), 9, (255, 255, 255), 1, cv2.LINE_AA)
            else:
                cv2.circle(annotated_frame, (px, py), 3, (200, 200, 200), -1, cv2.LINE_AA)

        # 4. Direct Head Position Callout Badge
        head_status_text = "HEAD: CORRECT [OK]"
        if 0 in lm_pixels:
            hx, hy = lm_pixels[0]
            head_bg_color = (0, 235, 120)

            if 11 in lm_pixels and 12 in lm_pixels:
                ls_y = lm_pixels[11][1]
                rs_y = lm_pixels[12][1]
                if abs(ls_y - rs_y) > 25:
                    head_status_text = "HEAD: TILTED / ADJUST [X]"
                    head_bg_color = (0, 45, 255)

            (hw, hh), _ = cv2.getTextSize(head_status_text, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
            cv2.rectangle(annotated_frame, (hx - int(hw / 2), hy - 32), (hx + int(hw / 2) + 8, hy - 10), (15, 15, 20), -1)
            cv2.rectangle(annotated_frame, (hx - int(hw / 2), hy - 32), (hx + int(hw / 2) + 8, hy - 10), head_bg_color, 1)
            cv2.putText(annotated_frame, head_status_text, (hx - int(hw / 2) + 4, hy - 16), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)

        # 5. Direct Knee & Joint Callouts & AR Guideline Arrows
        joint_configs = [
            (13, "left_elbow", "L-Elbow", -50, -18),
            (14, "right_elbow", "R-Elbow", 12, -18),
            (25, "left_knee", "L-Knee", -50, 22),
            (26, "right_knee", "R-Knee", 12, 22),
            (23, "left_hip", "L-Hip", -55, -2),
            (24, "right_hip", "R-Hip", 14, -2),
        ]

        left_knee_ok = True
        right_knee_ok = True

        for joint_id, angle_key, label, off_x, off_y in joint_configs:
            if joint_id in lm_pixels:
                px, py = lm_pixels[joint_id]
                angle_val = angles.get(angle_key, 0.0)
                status, color = cls.evaluate_joint_quality(angle_key, angle_val)

                if angle_key == "left_knee" and status == "INCORRECT":
                    left_knee_ok = False
                if angle_key == "right_knee" and status == "INCORRECT":
                    right_knee_ok = False

                icon = "[OK]" if status == "CORRECT" else ("[!]" if status == "MODERATE" else "[X]")
                callout_text = f"{label}: {int(angle_val)}° {icon}"
                (text_w, text_h), _ = cv2.getTextSize(callout_text, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)

                box_x = px + off_x
                box_y = py + off_y

                cv2.rectangle(annotated_frame, (box_x, box_y - text_h - 4), (box_x + text_w + 6, box_y + 4), (15, 15, 20), -1)
                cv2.rectangle(annotated_frame, (box_x, box_y - text_h - 4), (box_x + text_w + 6, box_y + 4), color, 1)
                cv2.putText(annotated_frame, callout_text, (box_x + 3, box_y - 1), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)

                if status == "INCORRECT":
                    target_dx = 35 if "left" in angle_key else -35
                    target_dy = -40
                    target_x = px + target_dx
                    target_y = py + target_dy

                    cv2.arrowedLine(annotated_frame, (px, py), (target_x, target_y), (0, 45, 255), 2, tipLength=0.35)
                    cv2.circle(annotated_frame, (target_x, target_y), 10, (0, 235, 120), 2, cv2.LINE_AA)
                    cv2.putText(annotated_frame, "CORRECT DIRECTION", (target_x + 12, target_y + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (0, 235, 120), 1, cv2.LINE_AA)

        # 6. Peak Flexion Zoom Callout Lens (When on peak frame)
        if is_peak_frame:
            target_id = 25 if 25 in lm_pixels else (26 if 26 in lm_pixels else (13 if 13 in lm_pixels else (14 if 14 in lm_pixels else None)))
            if target_id and target_id in lm_pixels:
                kx, ky = lm_pixels[target_id]
                cv2.circle(annotated_frame, (kx, ky), 28, (0, 215, 255), 3, cv2.LINE_AA)
                cv2.circle(annotated_frame, (kx, ky), 38, (0, 235, 120), 1, cv2.LINE_AA)
                cv2.rectangle(annotated_frame, (kx - 85, ky + 25), (kx + 85, ky + 52), (12, 16, 24), -1)
                cv2.rectangle(annotated_frame, (kx - 85, ky + 25), (kx + 85, ky + 52), (0, 215, 255), 1)
                cv2.putText(annotated_frame, "PEAK MOMENT (FREEZE)", (kx - 80, ky + 43), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 215, 255), 1, cv2.LINE_AA)

        # 7. Live Posture Analysis Panel (Top Left)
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

        # 8. Bottom Movement Phase Progress Bar
        cv2.rectangle(annotated_frame, (0, height - 35), (width, height), (12, 16, 24), -1)
        phase_label = f"MOVEMENT PHASE: {phase_name.upper()}  |  GOLDEN GHOST TARGET: ACTIVE"
        cv2.putText(annotated_frame, phase_label, (14, height - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 215, 255), 1, cv2.LINE_AA)

        # 9. Top HUD Header Banner
        cv2.rectangle(annotated_frame, (0, 0), (width, 42), (12, 16, 24), -1)
        timestamp_sec = frame_idx / fps if fps > 0 else 0
        hud_info = f"MOMENT INTELLIGENCE  |  Time: {timestamp_sec:.2f}s  |  Frame: {frame_idx}/{total_frames}"
        cv2.putText(annotated_frame, hud_info, (14, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 1, cv2.LINE_AA)

        # Form Status Badge on Top Right
        if overall_form_perfect:
            form_label = "FORM: PERFECT (CORRECT)"
            form_color = (0, 235, 120)
        else:
            form_label = f"FORM: ADJUST ({num_adjustments} JOINTS)"
            form_color = (0, 45, 255)

        (lbl_w, lbl_h), _ = cv2.getTextSize(form_label, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
        cv2.rectangle(annotated_frame, (width - lbl_w - 24, 6), (width - 8, 36), (20, 25, 35), -1)
        cv2.rectangle(annotated_frame, (width - lbl_w - 24, 6), (width - 8, 36), form_color, 1)
        cv2.putText(annotated_frame, form_label, (width - lbl_w - 16, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.45, form_color, 1, cv2.LINE_AA)

        return annotated_frame
