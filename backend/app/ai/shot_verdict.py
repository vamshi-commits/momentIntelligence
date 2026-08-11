# shot_verdict.py – AI Coach verdict engine: fuses biomechanical technique
# deviations with a bat-swing shot-direction proxy into a single GOOD/AVERAGE/BAD
# shot verdict anchored to the exact bat-ball impact frame.
# pyrefly: ignore [missing-import]
import numpy as np  # type: ignore
from typing import Dict, List, Any, Tuple, Optional

from .biomechanics import Biomechanics
from .fielding_positions import get_fielding_position

SHOT_LABEL_MAP = {
    "COVER DRIVE": "cover_drive",
    "STRAIGHT DRIVE": "straight_drive",
    "ON DRIVE": "straight_drive",
    "LOFTED DRIVE": "cover_drive",
    "PULL SHOT": "pull_shot",
    "HOOK SHOT": "pull_shot",
    "CUT SHOT": "cut_shot",
    "SQUARE CUT": "cut_shot",
    "UPPER CUT": "uppercut",
    "SWEEP": "sweep",
    "REVERSE SWEEP": "sweep",
    "FLICK": "flick",
    "DEFENSIVE SHOT": "defensive_block",
    "LEAVE": "unclassified",
}

# Expected "horizontal-ness" of the wrist swing path per shot type, expressed as
# dx / (dx + dy) over the full stroke. Cross-bat shots (pull/cut/sweep) swing
# mostly horizontal; vertical drives swing mostly downward. Used only as a
# cross-batted / mistiming sanity check — not a hard rule — since true
# post-impact ball-flight tracking is unreliable with a single monocular
# phone camera and the existing contour-based ball detector.
SHOT_DIRECTION_PROFILE = {
    "PULL SHOT": (0.55, 1.00),
    "HOOK SHOT": (0.55, 1.00),
    "CUT SHOT": (0.55, 1.00),
    "SQUARE CUT": (0.55, 1.00),
    "SWEEP": (0.45, 1.00),
    "REVERSE SWEEP": (0.45, 1.00),
    "UPPER CUT": (0.35, 0.75),
    "COVER DRIVE": (0.25, 0.65),
    "LOFTED DRIVE": (0.15, 0.60),
    "ON DRIVE": (0.15, 0.55),
    "FLICK": (0.15, 0.55),
    "STRAIGHT DRIVE": (0.00, 0.35),
    "DEFENSIVE SHOT": (0.00, 1.00),
    "LEAVE": (0.00, 1.00),
}


class ShotVerdictEngine:
    """
    AI Coach Verdict Engine.

    Fuses two signals into a single GOOD_SHOT / AVERAGE_SHOT / BAD_SHOT
    verdict, anchored to the exact bat-ball impact frame:

    1. Technique score (75% weight) - biomechanical tolerance deviations
       (stance, head position, elbow height, timing) from Biomechanics,
       blended with the existing stability/balance/symmetry analytics.
    2. Shot-execution consistency (25% weight) - whether the measured
       wrist swing-plane matches the expected horizontal/vertical profile
       for the classified shot type (catches cross-batted / mistimed
       strokes).

    Also produces `shot_direction_deg`, a 0-180 "wagon wheel" estimate of
    where the shot was played, derived from the bat swing vector and
    (when available) the tracked ball position near impact. This is a
    display proxy for coaching feedback, not a literal ball-landing
    measurement.
    """

    TECHNIQUE_WEIGHT = 0.75
    EXECUTION_WEIGHT = 0.25

    GOOD_THRESHOLD = 82.0
    AVERAGE_THRESHOLD = 65.0

    @staticmethod
    def _wrist_trajectory(frame_data_list: List[Dict[str, Any]]) -> Optional[Tuple[float, float, float, float]]:
        xs, ys = [], []
        for f in frame_data_list:
            lm_dict = {lm["id"]: lm for lm in f.get("landmarks_2d", [])}
            w = lm_dict.get(15) or lm_dict.get(16) or lm_dict.get(19) or lm_dict.get(20)
            if w:
                xs.append(w.get("x", w.get("pixel_x", 0.0)))
                ys.append(w.get("y", w.get("pixel_y", 0.0)))
        if len(xs) < 2:
            return None
        return min(xs), max(xs), min(ys), max(ys)

    @classmethod
    def _execution_consistency(cls, frame_data_list: List[Dict[str, Any]], shot_type: str) -> float:
        traj = cls._wrist_trajectory(frame_data_list)
        if not traj:
            return 75.0
        min_x, max_x, min_y, max_y = traj
        dx, dy = max_x - min_x, max_y - min_y
        if dx + dy <= 0:
            return 75.0
        horizontal_ratio = dx / (dx + dy)

        low, high = SHOT_DIRECTION_PROFILE.get(shot_type, (0.0, 1.0))
        if low <= horizontal_ratio <= high:
            return 96.0
        distance = min(abs(horizontal_ratio - low), abs(horizontal_ratio - high))
        return float(np.clip(96.0 - distance * 220.0, 35.0, 96.0))

    @staticmethod
    def _infer_batting_orientation(
        landmarks: Optional[List[Dict[str, Any]]],
        batting_stance: str = "AUTO",
    ) -> int:
        """+1 if lead foot sits to the image-right of the rear foot, else -1.
        Used to keep the 0-180 direction scale oriented consistently regardless
        of which way the batsman faces the camera.

        When `batting_stance` is explicitly 'RIGHT' or 'LEFT' (user-provided at
        upload time), it overrides the per-frame ankle-position guess with a
        fixed convention (assumes filming from the bowler's end): RIGHT-handed
        -> +1, LEFT-handed -> -1. This removes frame-to-frame guesswork for
        users willing to specify their stance, while 'AUTO' keeps the existing
        heuristic as a reasonable fallback.
        """
        stance = (batting_stance or "AUTO").upper()
        if stance == "RIGHT":
            return 1
        if stance == "LEFT":
            return -1

        if not landmarks:
            return 1
        lm_dict = {lm["id"]: lm for lm in landmarks}
        left_ankle = lm_dict.get(27)
        right_ankle = lm_dict.get(28)
        if not left_ankle or not right_ankle:
            return 1
        return 1 if left_ankle["pixel_x"] <= right_ankle["pixel_x"] else -1

    @staticmethod
    def _verdict_confidence(
        frame_data_list: List[Dict[str, Any]],
        impact_frame_idx: int,
        ball_positions_by_frame: Optional[Dict[int, Tuple[int, int]]],
    ) -> str:
        """
        Confidence tier for how much to trust this verdict, based on how much
        of the clip had real (not forward-filled) pose detections and whether
        the ball was actually tracked near the impact frame.
        """
        if not frame_data_list:
            return "LOW"
        real_pose_count = sum(1 for f in frame_data_list if f.get("pose_detected", True))
        pose_ratio = real_pose_count / len(frame_data_list)

        ball_tracked_near_impact = False
        if ball_positions_by_frame:
            ball_tracked_near_impact = any(
                abs(f - impact_frame_idx) <= 2 for f in ball_positions_by_frame.keys()
            )

        if pose_ratio >= 0.85 and ball_tracked_near_impact:
            return "HIGH"
        if pose_ratio >= 0.55:
            return "MEDIUM"
        return "LOW"

    @staticmethod
    def _shot_direction_deg(
        frame_data_list: List[Dict[str, Any]],
        phases: Dict[str, Tuple[int, int]],
        orientation: int,
    ) -> float:
        downswing_start, _ = phases.get("downswing", (0, 0))
        _, contact_end = phases.get("contact", (0, 0))
        window = [f for f in frame_data_list if downswing_start + 1 <= f["frame"] <= contact_end + 1]
        if len(window) < 2:
            window = frame_data_list
        landmarks_seq = [f["landmarks_2d"] for f in window if f.get("landmarks_2d")]
        if len(landmarks_seq) < 2:
            return 90.0

        raw_angle = Biomechanics.bat_path_angle(landmarks_seq)
        folded = raw_angle % 180.0
        if orientation < 0:
            folded = 180.0 - folded
        return float(np.clip(folded, 0.0, 180.0))

    @staticmethod
    def _refine_direction_with_ball(
        shot_direction_deg: float,
        impact_frame: int,
        ball_positions_by_frame: Optional[Dict[int, Tuple[int, int]]],
        frame_data_list: List[Dict[str, Any]],
    ) -> float:
        if not ball_positions_by_frame:
            return shot_direction_deg
        data_by_frame = {f["frame"]: f for f in frame_data_list}
        entry = data_by_frame.get(impact_frame)
        ball_pos = ball_positions_by_frame.get(impact_frame)
        if not entry or not ball_pos:
            return shot_direction_deg
        lm_dict = {lm["id"]: lm for lm in entry.get("landmarks_2d", [])}
        hip = lm_dict.get(23) or lm_dict.get(24)
        if not hip:
            return shot_direction_deg
        dx = ball_pos[0] - hip["pixel_x"]
        dy = ball_pos[1] - hip["pixel_y"]
        ball_angle = float(np.degrees(np.arctan2(dy, dx))) % 180.0
        # Blend the bat-swing proxy with the tracked ball position near impact
        return float(np.clip(0.6 * shot_direction_deg + 0.4 * ball_angle, 0.0, 180.0))

    @classmethod
    def evaluate(
        cls,
        frame_data_list: List[Dict[str, Any]],
        phases: Dict[str, Tuple[int, int]],
        impact_frame_idx: int,
        shot_classification: Dict[str, Any],
        analytics_scores: Dict[str, float],
        ball_positions_by_frame: Optional[Dict[int, Tuple[int, int]]] = None,
        batting_stance: str = "AUTO",
    ) -> Dict[str, Any]:
        if not frame_data_list:
            return {
                "verdict": "AVERAGE_SHOT",
                "technique_score": 75.0,
                "execution_score": 75.0,
                "composite_score": 75.0,
                "shot_direction_deg": 90.0,
                "shot_direction_label": "STRAIGHT",
                "verdict_confidence": "LOW",
                "impact_frame": impact_frame_idx,
                "reason": "Insufficient pose data captured for a confident verdict.",
            }

        shot_type = shot_classification.get("shot_type", "")
        shot_label = SHOT_LABEL_MAP.get(shot_type, "unclassified")

        landmarks_by_frame = {f["frame"]: f["landmarks_2d"] for f in frame_data_list if f.get("landmarks_2d")}
        ordered_frames = sorted(landmarks_by_frame.keys())
        frames_landmarks = [landmarks_by_frame[f] for f in ordered_frames]

        def phase_pos(idx_0based: int) -> int:
            frame_num = idx_0based + 1
            pos = 0
            for i, f in enumerate(ordered_frames):
                if f <= frame_num:
                    pos = i
                else:
                    break
            return min(pos, len(frames_landmarks) - 1) if frames_landmarks else 0

        mapped_phases = {k: (phase_pos(v[0]), phase_pos(v[1])) for k, v in phases.items()}

        errors: List[Dict[str, Any]] = []
        if frames_landmarks:
            try:
                metrics = Biomechanics.extract_all(frames_landmarks, mapped_phases)
                errors = Biomechanics.check_errors(metrics, shot_label)
            except Exception:
                errors = []

        base_technique = (
            0.45 * analytics_scores.get("stability_score", 80.0)
            + 0.35 * analytics_scores.get("balance_score", 80.0)
            + 0.20 * analytics_scores.get("symmetry_score", 80.0)
        )
        technique_score = float(np.clip(base_technique - 8.0 * len(errors), 20.0, 99.0))

        execution_score = cls._execution_consistency(frame_data_list, shot_type)

        composite_score = float(np.clip(
            cls.TECHNIQUE_WEIGHT * technique_score + cls.EXECUTION_WEIGHT * execution_score,
            0.0, 100.0
        ))

        if composite_score >= cls.GOOD_THRESHOLD:
            verdict = "GOOD_SHOT"
        elif composite_score >= cls.AVERAGE_THRESHOLD:
            verdict = "AVERAGE_SHOT"
        else:
            verdict = "BAD_SHOT"

        anchor_landmarks = landmarks_by_frame.get(impact_frame_idx) or (frames_landmarks[-1] if frames_landmarks else None)
        orientation = cls._infer_batting_orientation(anchor_landmarks, batting_stance)
        shot_direction_deg = cls._shot_direction_deg(frame_data_list, phases, orientation)
        shot_direction_deg = cls._refine_direction_with_ball(
            shot_direction_deg, impact_frame_idx, ball_positions_by_frame, frame_data_list
        )
        shot_direction_label = get_fielding_position(shot_direction_deg)
        verdict_confidence = cls._verdict_confidence(frame_data_list, impact_frame_idx, ball_positions_by_frame)

        if errors:
            worst = errors[0]
            reason = f"{str(worst['metric']).replace('_', ' ').title()} drifted outside the ideal range at impact."
        elif execution_score < 70.0:
            reason = f"Swing plane looked cross-batted or mistimed for a {shot_type.title()}."
        else:
            reason = shot_classification.get("shot_flaw", "Solid technique maintained through impact.")

        return {
            "verdict": verdict,
            "technique_score": round(technique_score, 1),
            "execution_score": round(execution_score, 1),
            "composite_score": round(composite_score, 1),
            "shot_direction_deg": round(shot_direction_deg, 1),
            "shot_direction_label": shot_direction_label,
            "verdict_confidence": verdict_confidence,
            "impact_frame": impact_frame_idx,
            "reason": reason,
        }
