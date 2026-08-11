# fielding_positions.py – maps the 0-180 degree "estimated shot direction"
# proxy onto named cricket fielding zones, so the AI Coach can say
# "played through COVER" instead of just showing a raw angle.
#
# Convention: 0 degrees = square on the off side (point), 90 degrees =
# straight down the pitch, 180 degrees = square on the leg side (square leg),
# matching the orientation already produced by ShotVerdictEngine's
# `_shot_direction_deg` (oriented using batting stance).
from typing import List, Tuple

FIELDING_ZONES: List[Tuple[float, float, str]] = [
    (0.0, 20.0, "THIRD MAN"),
    (20.0, 45.0, "POINT"),
    (45.0, 70.0, "COVER"),
    (70.0, 90.0, "MID-OFF"),
    (90.0, 110.0, "MID-ON"),
    (110.0, 135.0, "MID-WICKET"),
    (135.0, 160.0, "SQUARE LEG"),
    (160.0, 180.01, "FINE LEG"),
]


def get_fielding_position(shot_direction_deg: float) -> str:
    """Return the named fielding zone for a 0-180 degree shot-direction estimate."""
    deg = max(0.0, min(180.0, shot_direction_deg))
    for low, high, name in FIELDING_ZONES:
        if low <= deg < high:
            return name
    return "STRAIGHT"
