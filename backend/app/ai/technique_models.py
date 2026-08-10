# Technique models for AI Cricket Batting Coach
# Each shot type maps to tolerance ranges for key biomechanical metrics.
# Values are illustrative defaults based on typical coaching guidelines.

TECHNIQUE_TOLERANCES = {
    "cover_drive": {
        "foot_angle_deg": (30, 45),                # front foot angle relative to ball line
        "head_knee_offset_cm": (-5, 5),            # head over front knee
        "bat_path_deviation_deg": (-10, 10),       # deviation from ideal V‑path
        "elbow_height_cm": (20, 40),               # elbow height above waist at contact
        "timing_frames": (-2, 2),                  # frames early/late relative to ball arrival
    },
    "pull_shot": {
        "foot_angle_deg": (20, 35),
        "head_knee_offset_cm": (-5, 5),
        "bat_path_deviation_deg": (-15, 15),
        "elbow_height_cm": (15, 35),
        "timing_frames": (-3, 3),
    },
    "straight_drive": {
        "foot_angle_deg": (25, 40),
        "head_knee_offset_cm": (-5, 5),
        "bat_path_deviation_deg": (-8, 8),
        "elbow_height_cm": (18, 38),
        "timing_frames": (-2, 2),
    },
    "cut_shot": {
        "foot_angle_deg": (15, 30),
        "head_knee_offset_cm": (-5, 5),
        "bat_path_deviation_deg": (-12, 12),
        "elbow_height_cm": (12, 32),
        "timing_frames": (-2, 2),
    },
    "uppercut": {
        "foot_angle_deg": (10, 25),
        "head_knee_offset_cm": (-5, 5),
        "bat_path_deviation_deg": (-12, 12),
        "elbow_height_cm": (15, 35),
        "timing_frames": (-2, 2),
    },
    "sweep": {
        "foot_angle_deg": (20, 35),
        "head_knee_offset_cm": (-5, 5),
        "bat_path_deviation_deg": (-10, 10),
        "elbow_height_cm": (10, 30),
        "timing_frames": (-2, 2),
    },
    "defensive_block": {
        "foot_angle_deg": (5, 20),
        "head_knee_offset_cm": (-5, 5),
        "bat_path_deviation_deg": (-5, 5),
        "elbow_height_cm": (10, 30),
        "timing_frames": (-1, 1),
    },
    "flick": {
        "foot_angle_deg": (15, 30),
        "head_knee_offset_cm": (-5, 5),
        "bat_path_deviation_deg": (-8, 8),
        "elbow_height_cm": (12, 32),
        "timing_frames": (-2, 2),
    },
    "unclassified": {
        # Very permissive tolerances – used when shot label is unknown
        "foot_angle_deg": (0, 180),
        "head_knee_offset_cm": (-100, 100),
        "bat_path_deviation_deg": (-180, 180),
        "elbow_height_cm": (0, 200),
        "timing_frames": (-30, 30),
    },
}

def get_tolerances(shot_label: str):
    return TECHNIQUE_TOLERANCES.get(shot_label, TECHNIQUE_TOLERANCES["unclassified"])
