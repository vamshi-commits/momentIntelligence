# shot_segmenter.py – simple optical flow based phase detection (placeholder implementation)
# pyrefly: ignore [missing-import]
import cv2
# pyrefly: ignore [missing-import]
import numpy as np
from typing import List, Tuple, Dict

class ShotSegmenter:
    @staticmethod
    def segment(frames: List[np.ndarray]) -> Dict[str, Tuple[int, int]]:
        """Return rough frame ranges for the five swing phases.
        This placeholder uses frame intensity change detection to locate peaks.
        Returns dict with keys: 'stance', 'backlift', 'downswing', 'contact', 'followthrough'.
        """
        # Compute per-frame grayscale mean intensity differences
        diffs = []
        prev = None
        for f in frames:
            gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            if prev is None:
                diffs.append(0)
            else:
                diffs.append(np.mean(cv2.absdiff(gray, prev)))
            prev = gray
        # Simple heuristic: locate max diff as contact, then spread around it
        contact_idx = int(np.argmax(diffs))
        # Define windows (roughly 10% of total length for each phase)
        total = len(frames)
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
            phases[k] = (max(0, s), min(total - 1, e))
        return phases
