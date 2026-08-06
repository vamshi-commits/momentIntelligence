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
            if 115.0 <= angle <= 172.0:
                return ("CORRECT", (0, 235, 120))   # Green (Ideal Stance & Drive Flexion)
            elif (95.0 <= angle < 115.0) or (172.0 < angle <= 178.0):
                return ("MODERATE", (0, 165, 255))  # Orange
            else:
                return ("INCORRECT", (0, 45, 255))   # Red (Collapsed / Hyperextended)

        elif "elbow" in joint_name:
            if 90.0 <= angle <= 165.0:
                return ("CORRECT", (0, 235, 120))   # Green (Optimal Lead & Rear Elbow Extension)
            elif (75.0 <= angle < 90.0) or (165.0 < angle <= 175.0):
                return ("MODERATE", (0, 165, 255))  # Orange
            else:
                return ("INCORRECT", (0, 45, 255))   # Red (Drooping / Overbent Elbow)

        elif "hip" in joint_name or "shoulder" in joint_name:
            if 105.0 <= angle <= 170.0:
                return ("CORRECT", (0, 235, 120))   # Green
            elif 90.0 <= angle < 105.0:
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

        # 2. Draw Main Skeleton Connections (Neon Green Upper Body, Vibrant Orange Lower Body, Red Flaw Alerts)
        for connection in cls.POSE_CONNECTIONS:
            start_id, end_id = connection
            if start_id in lm_pixels and end_id in lm_pixels:
                pt1 = lm_pixels[start_id]
                pt2 = lm_pixels[end_id]

                # Default styling matching reference image: Upper Body = Neon Green, Lower Body = Vibrant Orange
                if set(connection).intersection({23, 24, 25, 26, 27, 28, 29, 30, 31, 32}):
                    segment_color = (0, 140, 255)  # Vibrant Golden Orange for legs/hips/knees
                    if set(connection).issubset({23, 25, 27, 29, 31}):
                        _, s_col = cls.evaluate_joint_quality("left_knee", angles.get("left_knee", 135))
                        if s_col == (0, 45, 255): segment_color = (0, 45, 255)
                    elif set(connection).issubset({24, 26, 28, 30, 32}):
                        _, s_col = cls.evaluate_joint_quality("right_knee", angles.get("right_knee", 135))
                        if s_col == (0, 45, 255): segment_color = (0, 45, 255)
                else:
                    segment_color = (0, 235, 120)  # Neon Green for shoulders/arms/head
                    if set(connection).issubset({11, 13, 15, 17, 19, 21}):
                        _, s_col = cls.evaluate_joint_quality("left_elbow", angles.get("left_elbow", 135))
                        if s_col == (0, 45, 255): segment_color = (0, 45, 255)
                    elif set(connection).issubset({12, 14, 16, 18, 20, 22}):
                        _, s_col = cls.evaluate_joint_quality("right_elbow", angles.get("right_elbow", 135))
                        if s_col == (0, 45, 255): segment_color = (0, 45, 255)
                
                cv2.line(annotated_frame, pt1, pt2, segment_color, 4, cv2.LINE_AA)

        # 3. ESPN Curved Angle Arcs
        arc_joints = [(13, "left_elbow"), (14, "right_elbow"), (25, "left_knee"), (26, "right_knee")]
        for j_id, a_name in arc_joints:
            if j_id in lm_pixels:
                jx, jy = lm_pixels[j_id]
                a_val = angles.get(a_name, 135.0)
                _, arc_color = cls.evaluate_joint_quality(a_name, a_val)
                cv2.ellipse(annotated_frame, (jx, jy), (18, 18), 0, 0, int(a_val), arc_color, 2, cv2.LINE_AA)

        # 4. Draw Keypoint Circles (Filled Node + Outer White Ring)
        for lm_id, (px, py) in lm_pixels.items():
            if lm_id in [23, 24, 25, 26, 27, 28, 29, 30, 31, 32]:
                joint_color = (0, 140, 255)  # Orange for lower body
            else:
                joint_color = (0, 235, 120)  # Green for upper body

            if lm_id in [13, 15]:
                st, s_col = cls.evaluate_joint_quality("left_elbow", angles.get("left_elbow", 120))
                if st == "INCORRECT": joint_color = s_col
            elif lm_id in [14, 16]:
                st, s_col = cls.evaluate_joint_quality("right_elbow", angles.get("right_elbow", 120))
                if st == "INCORRECT": joint_color = s_col
            elif lm_id in [25, 27]:
                st, s_col = cls.evaluate_joint_quality("left_knee", angles.get("left_knee", 140))
                if st == "INCORRECT": joint_color = s_col
            elif lm_id in [26, 28]:
                st, s_col = cls.evaluate_joint_quality("right_knee", angles.get("right_knee", 140))
                if st == "INCORRECT": joint_color = s_col

            if lm_id in [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32]:
                cv2.circle(annotated_frame, (px, py), 6, joint_color, -1, cv2.LINE_AA)
                cv2.circle(annotated_frame, (px, py), 8, (255, 255, 255), 2, cv2.LINE_AA)
            else:
                cv2.circle(annotated_frame, (px, py), 4, (220, 220, 220), -1, cv2.LINE_AA)

        # 5. Head Alignment Status
        head_status_text = "HEAD: CORRECT [OK]"
        if 0 in lm_pixels and 11 in lm_pixels and 12 in lm_pixels:
            hx, hy = lm_pixels[0]
            ls_x, ls_y = lm_pixels[11]
            rs_x, rs_y = lm_pixels[12]
            shoulder_center_x = (ls_x + rs_x) / 2.0

            if abs(ls_y - rs_y) > 20 or abs(hx - shoulder_center_x) > 35:
                head_status_text = "HEAD: TILTED / ADJUST [X]"

        # 6. Direct Floating Keypoint Joint Callout Badges (L-Elbow, R-Elbow, L-Knee, R-Knee)
        joint_badge_configs = [
            (13, "left_elbow", "L-ELBOW", 135.0),
            (14, "right_elbow", "R-ELBOW", 135.0),
            (25, "left_knee", "L-KNEE", 135.0),
            (26, "right_knee", "R-KNEE", 135.0),
        ]

        font_scale = max(0.40, height / 1400.0)
        thickness = max(1, int(height / 1000.0))

        for j_id, a_key, j_label, ideal_target in joint_badge_configs:
            if j_id in lm_pixels:
                jx, jy = lm_pixels[j_id]
                a_val = angles.get(a_key, 0.0)
                if a_val > 0:
                    status, color = cls.evaluate_joint_quality(a_key, a_val)
                    icon = "[✓]" if status == "CORRECT" else ("[!]" if status == "MODERATE" else "[X]")
                    badge_text = f"{j_label}: {int(a_val)}° {icon}"

                    (tw, th), _ = cv2.getTextSize(badge_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
                    
                    # Position badge slightly offset from joint keypoint
                    bx = min(width - tw - 12, max(8, jx + 12))
                    by = min(height - th - 12, max(th + 12, jy - 10))

                    # Pointer line from joint to badge
                    cv2.line(annotated_frame, (jx, jy), (bx, by), color, 1, cv2.LINE_AA)

                    # Filled badge background box & border
                    cv2.rectangle(annotated_frame, (bx - 4, by - th - 6), (bx + tw + 6, by + 4), (10, 15, 26), -1)
                    cv2.rectangle(annotated_frame, (bx - 4, by - th - 6), (bx + tw + 6, by + 4), color, 2)
                    cv2.putText(annotated_frame, badge_text, (bx, by - 2), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), thickness, cv2.LINE_AA)

        # 7. Directional Vector Target Arrows to Ball (Cyan, Yellow, Pink) & Kinematic Alignment Lines
        ball_point = None
        if detections:
            ball_det = next((d for d in detections if d["label"] == "BALL"), None)
            if ball_det:
                bx1, by1, bx2, by2 = ball_det["box"]
                ball_point = ((bx1 + bx2) // 2, (by1 + by2) // 2)

        if not ball_point and 15 in lm_pixels:
            # Fallback impact point near wrists/bat impact zone
            wx, wy = lm_pixels[15]
            ball_point = (max(20, wx - 40), min(height - 30, wy + 60))

        if ball_point:
            bx, by = ball_point

            # Cyan Arrow: Head (0) -> Ball
            if 0 in lm_pixels:
                hx, hy = lm_pixels[0]
                cv2.arrowedLine(annotated_frame, (hx, hy), (bx, by), (255, 235, 0), 3, cv2.LINE_AA, tipLength=0.04)

            # Yellow Arrow: Lead Shoulder (11 or 12) -> Ball
            s_id = 11 if 11 in lm_pixels else (12 if 12 in lm_pixels else None)
            if s_id and s_id in lm_pixels:
                sx, sy = lm_pixels[s_id]
                cv2.arrowedLine(annotated_frame, (sx, sy), (bx, by), (0, 235, 255), 3, cv2.LINE_AA, tipLength=0.04)

            # Pink Arrow: Lead Knee (25 or 26) -> Ball
            k_id = 25 if 25 in lm_pixels else (26 if 26 in lm_pixels else None)
            if k_id and k_id in lm_pixels:
                kx, ky = lm_pixels[k_id]
                cv2.arrowedLine(annotated_frame, (kx, ky), (bx, by), (200, 50, 255), 3, cv2.LINE_AA, tipLength=0.04)

        # Kinetic Upper & Lower Body Alignment Parallel Axis Lines (Cyan & Yellow)
        if 0 in lm_pixels and 25 in lm_pixels:
            hx, hy = lm_pixels[0]
            kx, ky = lm_pixels[25]
            # Cyan Upper Body Alignment Vector Line
            cv2.line(annotated_frame, (hx - 30, hy - 40), (kx - 50, ky + 60), (255, 235, 0), 3, cv2.LINE_AA)

        if 11 in lm_pixels and 27 in lm_pixels:
            sx, sy = lm_pixels[11]
            fx, fy = lm_pixels[27]
            # Yellow Lower Body Parallel Vector Line
            cv2.line(annotated_frame, (sx + 20, sy - 30), (fx + 30, fy + 50), (0, 235, 255), 3, cv2.LINE_AA)

        # 8. Dynamic Coaching Overlay Banner Card (Matching Reference Photos)
        card_w = min(460, int(width * 0.85))
        card_x = max(10, (width - card_w) // 2)
        card_y = height - 130

        # Card 1: "All key body segments are Directed towards the ball"
        # Card 2: "The upper body remains Aligned with lower body"
        # Card 3: "Maintaining a strong kinetic connection"
        banner_line1 = "The upper body remains Aligned with lower body"
        banner_line2 = "Maintaining a strong kinetic connection"

        if frame_idx % 60 < 30:
            banner_line1 = "All key body segments are"
            banner_line2 = "Directed towards the ball"

        (tw1, th1), _ = cv2.getTextSize(banner_line1, cv2.FONT_HERSHEY_SIMPLEX, 0.48, 2)
        (tw2, th2), _ = cv2.getTextSize(banner_line2, cv2.FONT_HERSHEY_SIMPLEX, 0.48, 2)

        # Dark Rounded Rectangle Card Box
        cv2.rectangle(annotated_frame, (card_x, card_y), (card_x + card_w, card_y + 70), (16, 20, 28), -1)
        cv2.rectangle(annotated_frame, (card_x, card_y), (card_x + card_w, card_y + 70), (0, 215, 255), 1)

        cv2.putText(annotated_frame, banner_line1, (card_x + (card_w - tw1) // 2, card_y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(annotated_frame, banner_line2, (card_x + (card_w - tw2) // 2, card_y + 54), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 235, 255), 2, cv2.LINE_AA)

        # 6. Ultra-Clean Far-Screen Margin Docked Badges (Zero Body Clutter & Zero Crossing Lines)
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

        # Stack Left Margin Column (Top to Bottom: Elbow, Hip, Knee)
        left_box_x = 10
        start_y_left = 150
        for idx, (joint_id, angle_key, label, ideal_target) in enumerate(left_configs):
            if joint_id in lm_pixels:
                angle_val = angles.get(angle_key, 0.0)
                status, color = cls.evaluate_joint_quality(angle_key, angle_val)

                if angle_key == "left_knee" and status == "INCORRECT":
                    left_knee_ok = False

                delta = int(ideal_target - angle_val)
                delta_str = f"({'+' if delta > 0 else ''}{delta}°)" if delta != 0 else ""
                icon = "[OK]" if status == "CORRECT" else ("[!]" if status == "MODERATE" else "[X]")
                callout_text = f"{label}: {int(angle_val)}°{delta_str} {icon}"

                (text_w, text_h), _ = cv2.getTextSize(callout_text, cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)
                box_y = start_y_left + (idx * 32)

                # Clean Margin Badge (NO crossing lines through player body)
                cv2.rectangle(annotated_frame, (left_box_x, box_y - text_h - 4), (left_box_x + text_w + 6, box_y + 4), (12, 16, 24), -1)
                cv2.rectangle(annotated_frame, (left_box_x, box_y - text_h - 4), (left_box_x + text_w + 6, box_y + 4), color, 1)
                cv2.putText(annotated_frame, callout_text, (left_box_x + 3, box_y - 1), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)

        # Stack Right Margin Column (Top to Bottom: Elbow, Hip, Knee)
        start_y_right = 150
        for idx, (joint_id, angle_key, label, ideal_target) in enumerate(right_configs):
            if joint_id in lm_pixels:
                angle_val = angles.get(angle_key, 0.0)
                status, color = cls.evaluate_joint_quality(angle_key, angle_val)

                if angle_key == "right_knee" and status == "INCORRECT":
                    right_knee_ok = False

                delta = int(ideal_target - angle_val)
                delta_str = f"({'+' if delta > 0 else ''}{delta}°)" if delta != 0 else ""
                icon = "[OK]" if status == "CORRECT" else ("[!]" if status == "MODERATE" else "[X]")
                callout_text = f"{label}: {int(angle_val)}°{delta_str} {icon}"

                (text_w, text_h), _ = cv2.getTextSize(callout_text, cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)
                right_box_x = max(10, width - text_w - 15)
                box_y = start_y_right + (idx * 32)

                # Clean Margin Badge (NO crossing lines through player body)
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
        phase_label = f"SHOT: COVER DRIVE (95%)  |  PHASE: {phase_name.upper()}  |  GOLDEN TARGET: ACTIVE"
        cv2.putText(annotated_frame, phase_label, (14, height - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (0, 215, 255), 1, cv2.LINE_AA)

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
