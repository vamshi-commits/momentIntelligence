# pyrefly: ignore [missing-import]
import numpy as np  # type: ignore
from typing import List, Dict, Any
# pyrefly: ignore [missing-import]
from scipy.signal import find_peaks  # type: ignore

class PeakMomentDetector:
    """
    Analyzes time-series movement trajectory data to detect "Perfect Moments"
    (Peak Range of Motion, Maximum Kinetic Symmetry, Optimal Joint Stack, and Phase Transition Peaks).
    """

    @staticmethod
    def detect_peak_moments(frame_data_list: List[Dict[str, Any]], fps: float = 30.0) -> List[Dict[str, Any]]:
        """
        Processes frame data time-series and identifies keyframes representing peak form execution.
        Returns a list of PeakMoment metadata objects sorted by timestamp.
        """
        if not frame_data_list or len(frame_data_list) < 5:
            return []

        fps = fps if fps > 0 else 30.0
        num_frames = len(frame_data_list)

        # Collect time-series vectors
        timestamps = [f["timestamp_sec"] for f in frame_data_list]
        left_knees = np.array([f["angles"].get("left_knee", 180.0) for f in frame_data_list])
        right_knees = np.array([f["angles"].get("right_knee", 180.0) for f in frame_data_list])
        left_elbows = np.array([f["angles"].get("left_elbow", 180.0) for f in frame_data_list])
        right_elbows = np.array([f["angles"].get("right_elbow", 180.0) for f in frame_data_list])
        left_hips = np.array([f["angles"].get("left_hip", 180.0) for f in frame_data_list])
        right_hips = np.array([f["angles"].get("right_hip", 180.0) for f in frame_data_list])

        # Composite knee depth (min angle = maximum flexion/depth in squat/lunge)
        avg_knees = (left_knees + right_knees) / 2.0
        
        # Composite elbow flexion
        avg_elbows = (left_elbows + right_elbows) / 2.0

        # Calculate Instantaneous Form Score per frame (0 - 100)
        form_scores = []
        for i in range(num_frames):
            lk, rk = left_knees[i], right_knees[i]
            le, re = left_elbows[i], right_elbows[i]
            lh, rh = left_hips[i], right_hips[i]

            # Symmetry penalty
            asymmetry = (abs(lk - rk) + abs(le - re) + abs(lh - rh)) / 3.0
            sym_score = max(0.0, 100.0 - asymmetry * 2.0)

            # Alignment score (favoring realistic movement range: 75° - 165°)
            knee_quality = 100.0 if (80.0 <= min(lk, rk) <= 120.0 or 160.0 <= max(lk, rk) <= 178.0) else 80.0
            
            frame_score = round(0.55 * sym_score + 0.45 * knee_quality, 1)
            form_scores.append(frame_score)

        form_scores_arr = np.array(form_scores)

        # 1. Detect Minima Peaks in Knee Angle (Peak Depth in Squats/Lunges)
        # Invert signal to find local minima using find_peaks
        inv_knee = -avg_knees
        knee_peaks, _ = find_peaks(inv_knee, distance=int(fps * 0.8), prominence=10)

        # 2. Detect Maxima Peaks in Form Score
        score_peaks, _ = find_peaks(form_scores_arr, distance=int(fps * 0.8), prominence=5)

        # Candidate frame indices
        candidate_frames = set(knee_peaks).union(set(score_peaks))

        # If no distinct peaks found via signal, select global max form frame and min knee frame
        if not candidate_frames:
            best_form_idx = int(np.argmax(form_scores_arr))
            candidate_frames.add(best_form_idx)
            best_depth_idx = int(np.argmin(avg_knees))
            candidate_frames.add(best_depth_idx)

        peak_moments = []
        for idx in sorted(list(candidate_frames)):
            if idx < 0 or idx >= num_frames:
                continue

            frame_num = frame_data_list[idx]["frame"]
            t_sec = timestamps[idx]
            score = float(form_scores_arr[idx])
            k_angle = float(avg_knees[idx])
            e_angle = float(avg_elbows[idx])

            # Labeling peak type
            if k_angle <= 125.0:
                label = "Peak Movement Depth (Squat / Flexion)"
                tip = f"Optimal joint flexion achieved ({round(k_angle, 1)}°) with balanced stability!"
            elif e_angle <= 100.0:
                label = "Peak Extension / Lockout"
                tip = f"Excellent upper-body extension ({round(e_angle, 1)}°) and post-extension balance."
            else:
                label = "Maximum Kinetic Alignment"
                tip = "Outstanding bilateral posture stack and symmetrical weight distribution!"

            peak_entry = {
                "frame": frame_num,
                "timestamp_sec": round(t_sec, 2),
                "form_score": round(score, 1),
                "label": label,
                "coaching_tip": tip,
                "knee_angle_deg": round(k_angle, 1),
                "elbow_angle_deg": round(e_angle, 1),
                "snapshot_filename": f"snapshot_peak_frame_{frame_num}.png"
            }
            peak_moments.append(peak_entry)

        # Return top 3 - 5 highest scoring peak moments
        peak_moments = sorted(peak_moments, key=lambda x: x["form_score"], reverse=True)[:5]
        return sorted(peak_moments, key=lambda x: x["frame"])
