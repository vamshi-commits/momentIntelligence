# pyrefly: ignore [missing-import]
import numpy as np  # type: ignore
from typing import Dict, Any, Tuple

class AngleCalculator:
    """
    Computes 3D/2D joint angles using vector mathematics.
    """

    @staticmethod
    def calculate_angle_3d(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
        """
        Calculate angle at vertex B formed by line segments BA and BC in 3D space.
        Returns angle in degrees (0.0 - 180.0).
        """
        ba = a - b
        bc = c - b

        norm_ba = np.linalg.norm(ba)
        norm_bc = np.linalg.norm(bc)

        if norm_ba == 0 or norm_bc == 0:
            return 0.0

        cosine_angle = np.dot(ba, bc) / (norm_ba * norm_bc)
        cosine_angle = np.clip(cosine_angle, -1.0, 1.0)

        angle = np.arccos(cosine_angle)
        return float(np.degrees(angle))

    @staticmethod
    def calculate_angle_2d(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
        """
        Calculate angle at vertex B formed by 2D line segments BA and BC on camera image plane.
        Returns angle in degrees (0.0 - 180.0).
        """
        ba = a[:2] - b[:2]
        bc = c[:2] - b[:2]

        norm_ba = np.linalg.norm(ba)
        norm_bc = np.linalg.norm(bc)

        if norm_ba == 0 or norm_bc == 0:
            return 0.0

        cosine_angle = np.dot(ba, bc) / (norm_ba * norm_bc)
        cosine_angle = np.clip(cosine_angle, -1.0, 1.0)

        angle = np.arccos(cosine_angle)
        return float(np.degrees(angle))

    @classmethod
    def compute_joint_angles(cls, landmarks: list) -> Dict[str, float]:
        """
        Extract key landmark points and calculate robust projected 2D/3D joint angles.
        Landmark indices follow MediaPipe Pose protocol:
        11: Left Shoulder, 12: Right Shoulder
        13: Left Elbow,    14: Right Elbow
        15: Left Wrist,    16: Right Wrist
        23: Left Hip,      24: Right Hip
        25: Left Knee,     26: Right Knee
        27: Left Ankle,    28: Right Ankle
        """
        coords_2d = {}
        coords_3d = {}
        for lm in landmarks:
            if "pixel_x" in lm and "pixel_y" in lm:
                coords_2d[lm["id"]] = np.array([lm["pixel_x"], lm["pixel_y"]], dtype=np.float64)
            else:
                coords_2d[lm["id"]] = np.array([lm["x"], lm["y"]], dtype=np.float64)
            coords_3d[lm["id"]] = np.array([lm["x"], lm["y"], lm["z"]], dtype=np.float64)

        def get_pt2d(idx: int) -> np.ndarray:
            return coords_2d.get(idx, np.zeros(2, dtype=np.float64))

        def get_pt3d(idx: int) -> np.ndarray:
            return coords_3d.get(idx, np.zeros(3, dtype=np.float64))

        angles = {
            "left_elbow": cls.calculate_angle_2d(get_pt2d(11), get_pt2d(13), get_pt2d(15)),
            "right_elbow": cls.calculate_angle_2d(get_pt2d(12), get_pt2d(14), get_pt2d(16)),
            "left_knee": cls.calculate_angle_2d(get_pt2d(23), get_pt2d(25), get_pt2d(27)),
            "right_knee": cls.calculate_angle_2d(get_pt2d(24), get_pt2d(26), get_pt2d(28)),
            "left_hip": cls.calculate_angle_2d(get_pt2d(11), get_pt2d(23), get_pt2d(25)),
            "right_hip": cls.calculate_angle_2d(get_pt2d(12), get_pt2d(24), get_pt2d(26)),
            "left_shoulder": cls.calculate_angle_2d(get_pt2d(23), get_pt2d(11), get_pt2d(13)),
            "right_shoulder": cls.calculate_angle_2d(get_pt2d(24), get_pt2d(12), get_pt2d(14)),
        }

        return angles
