# shot_segmenter.py – simple optical flow based phase detection (placeholder implementation)
# pyrefly: ignore [missing-import]
import cv2
# pyrefly: ignore [missing-import]
import numpy as np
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
    def segment_from_diffs(diffs: List[float]) -> Dict[str, Tuple[int, int]]:
        """Return rough frame ranges for the five swing phases from precomputed
        per-frame grayscale intensity diffs. Returns dict with keys:
        'stance', 'backlift', 'downswing', 'contact', 'followthrough'.
        """
        total = len(diffs)
        if total == 0:
            return {
                "stance": (0, 0),
                "backlift": (0, 0),
                "downswing": (0, 0),
                "contact": (0, 0),
                "followthrough": (0, 0),
            }

        # Simple heuristic: locate max diff as contact, then spread around it
        contact_idx = int(np.argmax(diffs))
        w = max(5, total // 20)
        phases = {
            "stance": (max(0, contact_idx - 4 * w), contact_idx - 3 * w),
            "backlift": (max(0, contact_idx - 3 * w), contact_idx - 2 * w),
            "downswing": (max(0, contact_idx - 2 * w), contact_idx - w),
            "contact": (contact_idx - w // 2, contact_idx + w // 2),
            "followthrough": (contact_idx + w, min(total, contact_idx + 4 * w)),
        }
        # Clamp ranges
        for k, (s, e) in phases.items():
            phases[k] = (max(0, s), min(total - 1, max(s, e)))
        return phases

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
    ) -> int:
        """
        Refine the exact bat-ball impact frame number (1-indexed, matches
        frame_data_list[i]['frame']) using peak wrist speed within the
        'contact' phase window, optionally snapped to the frame where the
        tracked ball passes closest to the wrist/bat position.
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

        speeds: List[Tuple[int, float]] = []
        for i in range(1, len(candidate_frames)):
            p1 = wrist_point(data_by_frame[candidate_frames[i - 1]])
            p2 = wrist_point(data_by_frame[candidate_frames[i]])
            speed = float(np.hypot(p2[0] - p1[0], p2[1] - p1[1])) if (p1 and p2) else 0.0
            speeds.append((candidate_frames[i], speed))

        if not speeds:
            return candidate_frames[0] if candidate_frames else all_frames[0]

        impact_frame = max(speeds, key=lambda t: t[1])[0]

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
