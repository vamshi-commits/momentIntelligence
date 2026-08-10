# biomechanics.py – extract required metrics from MediaPipe landmarks
# pyrefly: ignore [missing-import]
import numpy as np
from typing import List, Dict, Tuple
from .technique_models import get_tolerances

class Biomechanics:
    @staticmethod
    def _landmark_px(landmarks: List[Dict], idx: int) -> Tuple[float, float]:
        lm = next(l for l in landmarks if l["id"] == idx)
        return lm["pixel_x"], lm["pixel_y"]

    @staticmethod
    def foot_spacing(landmarks: List[Dict]) -> float:
        # Use left (23) and right (24) foot ankle positions to compute distance in cm (approx)
        lx, ly = Biomechanics._landmark_px(landmarks, 23)
        rx, ry = Biomechanics._landmark_px(landmarks, 24)
        return np.hypot(lx - rx, ly - ry)

    @staticmethod
    def foot_angle(landmarks: List[Dict]) -> float:
        # Angle between line connecting feet and the horizontal axis
        lx, ly = Biomechanics._landmark_px(landmarks, 23)
        rx, ry = Biomechanics._landmark_px(landmarks, 24)
        dx = rx - lx
        dy = ry - ly
        angle = np.degrees(np.arctan2(dy, dx))
        return angle % 360

    @staticmethod
    def head_knee_offset(landmarks: List[Dict]) -> float:
        # Vertical distance between head (0) and front knee (25)
        hx, hy = Biomechanics._landmark_px(landmarks, 0)
        kx, ky = Biomechanics._landmark_px(landmarks, 25)
        return hy - ky  # positive if head above knee

    @staticmethod
    def bat_path_angle(landmarks_seq: List[List[Dict]]) -> float:
        # Approximate swing plane using wrist (15) and elbow (13) over contact frames
        start = landmarks_seq[0]
        end = landmarks_seq[-1]
        sx, sy = Biomechanics._landmark_px(start, 15)
        ex, ey = Biomechanics._landmark_px(end, 15)
        angle = np.degrees(np.arctan2(ey - sy, ex - sx))
        return angle % 360

    @staticmethod
    def elbow_height(landmarks: List[Dict]) -> float:
        # Height of elbow (13) relative to hip (23)
        ex, ey = Biomechanics._landmark_px(landmarks, 13)
        hx, hy = Biomechanics._landmark_px(landmarks, 23)
        return hy - ey

    @staticmethod
    def timing_offset(contact_frame: int, ball_arrival_frame: int) -> int:
        return contact_frame - ball_arrival_frame

    @staticmethod
    def extract_all(frames_landmarks: List[List[Dict]], phases: Dict[str, Tuple[int, int]]) -> Dict:
        # Compute metrics for each phase; for simplicity we only compute a subset used for error detection
        metrics = {}
        # foot angle from stance phase
        stance_start, stance_end = phases["stance"]
        foot_angle = Biomechanics.foot_angle(frames_landmarks[stance_start])
        metrics["foot_angle_deg"] = foot_angle
        # head over knee at contact
        contact_start, contact_end = phases["contact"]
        head_offset = Biomechanics.head_knee_offset(frames_landmarks[contact_start])
        metrics["head_knee_offset_cm"] = head_offset
        # bat path deviation using downswing to contact frames
        downswing_start, downswing_end = phases["downswing"]
        bat_angle = Biomechanics.bat_path_angle(frames_landmarks[downswing_start:contact_end])
        metrics["bat_path_deviation_deg"] = bat_angle
        # elbow height at contact
        elbow_h = Biomechanics.elbow_height(frames_landmarks[contact_start])
        metrics["elbow_height_cm"] = elbow_h
        # timing – placeholder (assume ball arrival frame is contact_start - 3)
        ball_arrival = max(0, contact_start - 3)
        metrics["timing_frames"] = Biomechanics.timing_offset(contact_start, ball_arrival)
        return metrics

    @staticmethod
    def check_errors(metrics: Dict, shot_label: str) -> List[Dict]:
        tolerances = get_tolerances(shot_label)
        errors = []
        for key, (low, high) in tolerances.items():
            val = metrics.get(key)
            if val is None:
                continue
            if not (low <= val <= high):
                errors.append({"metric": key, "value": val, "expected": (low, high)})
        return errors
