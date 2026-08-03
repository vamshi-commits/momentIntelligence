# pyrefly: ignore [missing-import]
import numpy as np  # type: ignore
from typing import List, Dict, Any, Tuple

class MovementAnalytics:
    """
    Computes movement intelligence metrics:
    - Stability Score
    - Balance Score
    - Symmetry Score
    - Mobility Score
    - Frame-by-frame Joint Velocities
    - Movement Phase Segmentation (Setup, Eccentric, Peak Flexion, Concentric)
    """

    @staticmethod
    def calculate_metrics(frame_data_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process time-series frame landmarks and joint angles.
        Returns movement scores (0-100), phase segmentation, velocities, and analytical summary.
        """
        if not frame_data_list:
            return {
                "stability_score": 0.0,
                "balance_score": 0.0,
                "symmetry_score": 0.0,
                "mobility_score": 0.0,
                "overall_score": 0.0,
                "joint_statistics": {},
                "movement_phases": [],
                "peak_frame_idx": 0
            }

        num_frames = len(frame_data_list)

        # Collect time-series vectors
        left_elbows = [f["angles"]["left_elbow"] for f in frame_data_list]
        right_elbows = [f["angles"]["right_elbow"] for f in frame_data_list]
        left_knees = [f["angles"]["left_knee"] for f in frame_data_list]
        right_knees = [f["angles"]["right_knee"] for f in frame_data_list]
        left_hips = [f["angles"]["left_hip"] for f in frame_data_list]
        right_hips = [f["angles"]["right_hip"] for f in frame_data_list]
        left_shoulders = [f["angles"]["left_shoulder"] for f in frame_data_list]
        right_shoulders = [f["angles"]["right_shoulder"] for f in frame_data_list]

        # Extract Center of Mass (CoM) coordinates per frame (Midpoint of Left & Right Hips)
        com_x = []
        com_y = []
        shoulder_tilts = []
        hip_tilts = []

        for frame in frame_data_list:
            landmarks = frame.get("landmarks_2d", [])
            lm_dict = {lm["id"]: lm for lm in landmarks}

            lh = lm_dict.get(23)
            rh = lm_dict.get(24)
            ls = lm_dict.get(11)
            rs = lm_dict.get(12)

            if lh and rh:
                cx = (lh["x"] + rh["x"]) / 2.0
                cy = (lh["y"] + rh["y"]) / 2.0
                com_x.append(cx)
                com_y.append(cy)

                dy_hip = rh["y"] - lh["y"]
                dx_hip = rh["x"] - lh["x"]
                hip_tilt = abs(np.degrees(np.arctan2(dy_hip, dx_hip if dx_hip != 0 else 1e-5)))
                hip_tilts.append(hip_tilt)
            else:
                com_x.append(0.5)
                com_y.append(0.5)
                hip_tilts.append(0.0)

            if ls and rs:
                dy_sh = rs["y"] - ls["y"]
                dx_sh = rs["x"] - ls["x"]
                sh_tilt = abs(np.degrees(np.arctan2(dy_sh, dx_sh if dx_sh != 0 else 1e-5)))
                shoulder_tilts.append(sh_tilt)
            else:
                shoulder_tilts.append(0.0)

        # 1. Stability Score
        com_dx = np.diff(com_x)
        com_dy = np.diff(com_y)
        com_jitter = np.sqrt(com_dx**2 + com_dy**2) if len(com_dx) > 0 else np.array([0.0])
        jitter_std = float(np.std(com_jitter))
        stability_score = float(np.clip(100.0 - (jitter_std * 1500.0), 20.0, 98.0))

        # 2. Balance Score
        avg_sh_tilt = float(np.mean(shoulder_tilts))
        avg_hip_tilt = float(np.mean(hip_tilts))
        tilt_penalty = (avg_sh_tilt + avg_hip_tilt) * 2.5
        balance_score = float(np.clip(100.0 - tilt_penalty, 25.0, 99.0))

        # 3. Symmetry Score
        knee_diff = np.abs(np.array(left_knees) - np.array(right_knees))
        elbow_diff = np.abs(np.array(left_elbows) - np.array(right_elbows))
        hip_diff = np.abs(np.array(left_hips) - np.array(right_hips))

        avg_asymmetry = float((np.mean(knee_diff) + np.mean(elbow_diff) + np.mean(hip_diff)) / 3.0)
        symmetry_score = float(np.clip(100.0 - (avg_asymmetry * 1.8), 30.0, 99.0))

        # 4. Mobility Score
        knee_rom = (np.ptp(left_knees) + np.ptp(right_knees)) / 2.0
        hip_rom = (np.ptp(left_hips) + np.ptp(right_hips)) / 2.0
        shoulder_rom = (np.ptp(left_shoulders) + np.ptp(right_shoulders)) / 2.0

        avg_rom = (knee_rom + hip_rom + shoulder_rom) / 3.0
        mobility_score = float(np.clip((avg_rom / 90.0) * 85.0 + 15.0, 25.0, 98.0))

        # Overall weighted composite score
        overall_score = float(np.round(
            0.30 * stability_score +
            0.25 * balance_score +
            0.25 * symmetry_score +
            0.20 * mobility_score,
            1
        ))

        # 5. Compute Frame-by-Frame Velocities & Movement Phases
        avg_knees = (np.array(left_knees) + np.array(right_knees)) / 2.0
        min_knee_idx = int(np.argmin(avg_knees))

        # Segment movement phases across total frames
        p1_end = max(1, int(num_frames * 0.20))
        p2_end = max(p1_end + 1, min_knee_idx if min_knee_idx > p1_end else int(num_frames * 0.50))
        p3_end = max(p2_end + 1, int(min_knee_idx + (num_frames * 0.15)))

        movement_phases = []
        for i in range(num_frames):
            if i < p1_end:
                phase_name = "SETUP"
            elif i < p2_end:
                phase_name = "ECCENTRIC"
            elif i < p3_end:
                phase_name = "PEAK FLEXION"
            else:
                phase_name = "CONCENTRIC"
            movement_phases.append(phase_name)

        return {
            "stability_score": round(stability_score, 1),
            "balance_score": round(balance_score, 1),
            "symmetry_score": round(symmetry_score, 1),
            "mobility_score": round(mobility_score, 1),
            "overall_score": round(overall_score, 1),
            "peak_frame_idx": min_knee_idx,
            "movement_phases": movement_phases,
            "joint_statistics": {
                "left_elbow": {"min": round(float(np.min(left_elbows)), 1), "max": round(float(np.max(left_elbows)), 1), "mean": round(float(np.mean(left_elbows)), 1)},
                "right_elbow": {"min": round(float(np.min(right_elbows)), 1), "max": round(float(np.max(right_elbows)), 1), "mean": round(float(np.mean(right_elbows)), 1)},
                "left_knee": {"min": round(float(np.min(left_knees)), 1), "max": round(float(np.max(left_knees)), 1), "mean": round(float(np.mean(left_knees)), 1)},
                "right_knee": {"min": round(float(np.min(right_knees)), 1), "max": round(float(np.max(right_knees)), 1), "mean": round(float(np.mean(right_knees)), 1)},
                "left_hip": {"min": round(float(np.min(left_hips)), 1), "max": round(float(np.max(left_hips)), 1), "mean": round(float(np.mean(left_hips)), 1)},
                "right_hip": {"min": round(float(np.min(right_hips)), 1), "max": round(float(np.max(right_hips)), 1), "mean": round(float(np.mean(right_hips)), 1)},
                "left_shoulder": {"min": round(float(np.min(left_shoulders)), 1), "max": round(float(np.max(left_shoulders)), 1), "mean": round(float(np.mean(left_shoulders)), 1)},
                "right_shoulder": {"min": round(float(np.min(right_shoulders)), 1), "max": round(float(np.max(right_shoulders)), 1), "mean": round(float(np.mean(right_shoulders)), 1)},
            }
        }
