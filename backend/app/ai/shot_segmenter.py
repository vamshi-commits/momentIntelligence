# shot_segmenter.py – simple optical flow based phase detection (placeholder implementation)
# pyrefly: ignore [missing-import]
import cv2
# pyrefly: ignore [missing-import]
import numpy as np
# pyrefly: ignore [missing-import]
from scipy.signal import find_peaks
from typing import List, Tuple, Dict, Optional

class ShotSegmenter:
    @staticmethod
    def compute_frame_diffs(video_path: str) -> List[float]:
        """Stream a video and compute per-frame grayscale mean intensity diffs
        without holding every decoded frame in memory (cheap alternative to
        passing a full frame list around for long clips).
        """
        cap = cv2.VideoCapture(video_path)
        diffs: List[float] = []
        prev = None
        while True:
            ret, f = cap.read()
            if not ret:
                break
            gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            if prev is None:
                diffs.append(0.0)
            else:
                diffs.append(float(np.mean(cv2.absdiff(gray, prev))))
            prev = gray
        cap.release()
        return diffs

    @staticmethod
    def _build_phase_windows(contact_idx: int, total: int, w: int) -> Dict[str, Tuple[int, int]]:
        phases = {
            "stance": (max(0, contact_idx - 4 * w), contact_idx - 3 * w),
            "backlift": (max(0, contact_idx - 3 * w), contact_idx - 2 * w),
            "downswing": (max(0, contact_idx - 2 * w), contact_idx - w),
            "contact": (contact_idx - w // 2, contact_idx + w // 2),
            "followthrough": (contact_idx + w, min(total, contact_idx + 4 * w)),
        }
        for k, (s, e) in phases.items():
            phases[k] = (max(0, s), min(total - 1, max(s, e)))
        return phases

    @staticmethod
    def segment_from_diffs(diffs: List[float]) -> Dict[str, Tuple[int, int]]:
        """Return rough frame ranges for the five swing phases from precomputed
        per-frame grayscale intensity diffs. Returns dict with keys:
        'stance', 'backlift', 'downswing', 'contact', 'followthrough'.
        """
        total = len(diffs)
        if total == 0:
            return ShotSegmenter._build_phase_windows(0, 0, 1)

        # Simple heuristic: locate max diff as contact, then spread around it
        contact_idx = int(np.argmax(diffs))
        w = max(5, total // 20)
        return ShotSegmenter._build_phase_windows(contact_idx, total, w)

    @staticmethod
    def segment_multiple(
        diffs: List[float],
        min_gap_frames: Optional[int] = None,
    ) -> List[Dict[str, Tuple[int, int]]]:
        """
        Detect multiple candidate shots (net-session videos with several
        deliveries) from precomputed grayscale intensity diffs. Uses
        scipy.signal.find_peaks (same approach as PeakMomentDetector) to find
        several local contact-motion peaks instead of only the single global
        maximum, spacing them at least `min_gap_frames` apart so one shot's
        follow-through isn't mistaken for a second shot.

        Returns a list of per-shot phase-window dicts, one per detected shot,
        ordered by frame position.
        """
        total = len(diffs)
        if total == 0:
            return []

        if min_gap_frames is None:
            min_gap_frames = max(15, total // 12)

        diffs_arr = np.array(diffs, dtype=np.float64)
        prominence = max(1.0, float(np.std(diffs_arr)))
        peak_indices, _ = find_peaks(diffs_arr, distance=min_gap_frames, prominence=prominence)

        if len(peak_indices) == 0:
            # Fall back to the single strongest peak (same behavior as segment_from_diffs)
            peak_indices = np.array([int(np.argmax(diffs_arr))])

        ordered_peaks = sorted(int(p) for p in peak_indices)

        shots: List[Dict[str, Tuple[int, int]]] = []
        for i, contact_idx in enumerate(ordered_peaks):
            prev_peak = ordered_peaks[i - 1] if i > 0 else None
            next_peak = ordered_peaks[i + 1] if i < len(ordered_peaks) - 1 else None

            # Local window sized so neighboring shots' phase ranges don't overlap
            w = max(5, total // 20)
            if prev_peak is not None:
                w = min(w, max(3, (contact_idx - prev_peak) // 2))
            if next_peak is not None:
                w = min(w, max(3, (next_peak - contact_idx) // 2))
            w = max(3, w)

            shots.append(ShotSegmenter._build_phase_windows(contact_idx, total, w))

        return shots

    @staticmethod
    def segment(frames: List[np.ndarray]) -> Dict[str, Tuple[int, int]]:
        """Return rough frame ranges for the five swing phases.
        This placeholder uses frame intensity change detection to locate peaks.
        Returns dict with keys: 'stance', 'backlift', 'downswing', 'contact', 'followthrough'.
        """
        diffs = []
        prev = None
        for f in frames:
            gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            if prev is None:
                diffs.append(0.0)
            else:
                diffs.append(float(np.mean(cv2.absdiff(gray, prev))))
            prev = gray
        return ShotSegmenter.segment_from_diffs(diffs)

    @staticmethod
    def detect_impact_frame(
        frame_data_list: List[Dict],
        phases: Dict[str, Tuple[int, int]],
        ball_positions_by_frame: Optional[Dict[int, Tuple[int, int]]] = None,
        bat_positions_by_frame: Optional[Dict[int, Tuple[int, int]]] = None,
    ) -> int:
        """
        Refine the exact bat-ball impact frame number (1-indexed, matches
        frame_data_list[i]['frame']) using a composite of:
        - wrist speed (existing signal)
        - wrist jerk / acceleration (change in speed — impact is a sharp
          deceleration-then-redirection point, not just peak speed)
        - bat bounding-box motion, when tracked, as a corroborating signal
        within the 'contact' phase window, then optionally snapped to the
        frame where the tracked ball passes closest to the wrist/bat.
        """
        if not frame_data_list:
            return 1

        data_by_frame = {f["frame"]: f for f in frame_data_list}
        all_frames = sorted(data_by_frame.keys())

        contact_start, contact_end = phases.get("contact", (0, len(all_frames) - 1))
        pad = 3
        window_start = max(1, contact_start + 1 - pad)
        window_end = contact_end + 1 + pad

        def wrist_point(entry: Dict) -> Optional[Tuple[float, float]]:
            lm_dict = {lm["id"]: lm for lm in entry.get("landmarks_2d", [])}
            w = lm_dict.get(15) or lm_dict.get(16) or lm_dict.get(19) or lm_dict.get(20)
            if not w:
                return None
            return (w.get("pixel_x", 0.0), w.get("pixel_y", 0.0))

        candidate_frames = [f for f in all_frames if window_start <= f <= window_end]
        if len(candidate_frames) < 2:
            candidate_frames = all_frames
        if len(candidate_frames) < 2:
            return candidate_frames[0] if candidate_frames else all_frames[0]

        speeds: List[Tuple[int, float]] = []
        for i in range(1, len(candidate_frames)):
            p1 = wrist_point(data_by_frame[candidate_frames[i - 1]])
            p2 = wrist_point(data_by_frame[candidate_frames[i]])
            speed = float(np.hypot(p2[0] - p1[0], p2[1] - p1[1])) if (p1 and p2) else 0.0
            speeds.append((candidate_frames[i], speed))

        # Jerk: how sharply wrist speed changes frame-to-frame — impact is a
        # sudden redirection, so it shows up as a jerk spike even when raw
        # speed itself isn't at its absolute peak.
        jerks: List[Tuple[int, float]] = []
        for i in range(1, len(speeds)):
            jerks.append((speeds[i][0], abs(speeds[i][1] - speeds[i - 1][1])))

        # Bat bounding-box motion, when available, corroborates the same event
        bat_speeds: List[Tuple[int, float]] = []
        if bat_positions_by_frame:
            bat_frames = sorted(f for f in bat_positions_by_frame.keys() if window_start <= f <= window_end)
            for i in range(1, len(bat_frames)):
                f0, f1 = bat_frames[i - 1], bat_frames[i]
                if f1 - f0 <= 2:
                    p0, p1 = bat_positions_by_frame[f0], bat_positions_by_frame[f1]
                    bat_speeds.append((f1, float(np.hypot(p1[0] - p0[0], p1[1] - p0[1]))))

        def normalize(pairs: List[Tuple[int, float]]) -> Dict[int, float]:
            if not pairs:
                return {}
            vmax = max(v for _, v in pairs) or 1.0
            return {f: v / vmax for f, v in pairs}

        norm_speed = normalize(speeds)
        norm_jerk = normalize(jerks)
        norm_bat = normalize(bat_speeds)

        composite: Dict[int, float] = {}
        for f in candidate_frames:
            composite[f] = (
                0.55 * norm_speed.get(f, 0.0)
                + 0.25 * norm_jerk.get(f, 0.0)
                + 0.20 * norm_bat.get(f, 0.0)
            )

        impact_frame = max(composite.items(), key=lambda kv: kv[1])[0] if composite else candidate_frames[0]

        # Snap to the frame where the tracked ball passes closest to the wrist, if available
        if ball_positions_by_frame:
            best_frame = impact_frame
            best_dist = None
            for f in candidate_frames:
                entry = data_by_frame.get(f)
                ball_pos = ball_positions_by_frame.get(f)
                if not entry or not ball_pos:
                    continue
                wp = wrist_point(entry)
                if not wp:
                    continue
                dist = float(np.hypot(wp[0] - ball_pos[0], wp[1] - ball_pos[1]))
                if best_dist is None or dist < best_dist:
                    best_dist = dist
                    best_frame = f
            if best_dist is not None:
                impact_frame = best_frame

        return impact_frame
