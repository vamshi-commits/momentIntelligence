# pyrefly: ignore [missing-import]
import cv2  # type: ignore
# pyrefly: ignore [missing-import]
import numpy as np  # type: ignore
import logging
from typing import Dict, List, Any, Optional, Tuple

logger = logging.getLogger("pose_extractor")

class PoseExtractor:
    """
    Extracts 33 body landmarks using MediaPipe Pose solution.
    Provides robust fallback handling across different MediaPipe versions.
    """
    def __init__(
        self,
        static_image_mode: bool = False,
        model_complexity: int = 2,
        smooth_landmarks: bool = True,
        min_detection_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5
    ):
        self.pose = None
        self.mp_pose = None

        try:
            import mediapipe as mp  # type: ignore
            solutions = getattr(mp, "solutions", None)
            if solutions and hasattr(solutions, "pose"):
                self.mp_pose = solutions.pose
                self.pose = self.mp_pose.Pose(
                    static_image_mode=static_image_mode,
                    model_complexity=model_complexity,
                    smooth_landmarks=smooth_landmarks,
                    min_detection_confidence=min_detection_confidence,
                    min_tracking_confidence=min_tracking_confidence
                )
        except Exception as e:
            logger.warning(f"MediaPipe initialization warning: {e}")

    def process_frame(self, frame_bgr: np.ndarray) -> Optional[Dict[str, Any]]:
        if not self.pose:
            return None

        try:
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            results = self.pose.process(frame_rgb)

            if not results or not results.pose_landmarks:
                return None

            height, width, _ = frame_bgr.shape
            landmarks_2d = []
            landmarks_3d = []

            for idx, landmark in enumerate(results.pose_landmarks.landmark):
                name = f"LANDMARK_{idx}"
                if self.mp_pose and hasattr(self.mp_pose, "PoseLandmark"):
                    try:
                        name = self.mp_pose.PoseLandmark(idx).name
                    except Exception:
                        pass

                landmarks_2d.append({
                    "id": idx,
                    "name": name,
                    "x": float(landmark.x),
                    "y": float(landmark.y),
                    "z": float(landmark.z),
                    "visibility": float(landmark.visibility),
                    "pixel_x": int(landmark.x * width),
                    "pixel_y": int(landmark.y * height)
                })

            if hasattr(results, "pose_world_landmarks") and results.pose_world_landmarks:
                for idx, landmark in enumerate(results.pose_world_landmarks.landmark):
                    landmarks_3d.append({
                        "id": idx,
                        "name": f"LANDMARK_{idx}",
                        "x": float(landmark.x),
                        "y": float(landmark.y),
                        "z": float(landmark.z),
                        "visibility": float(landmark.visibility)
                    })
            # EMA Keypoint Smoothing Filter (alpha = 0.75) to eliminate keypoint jitter
            if hasattr(self, "prev_landmarks_2d") and self.prev_landmarks_2d and len(self.prev_landmarks_2d) == len(landmarks_2d):
                alpha = 0.75
                for i in range(len(landmarks_2d)):
                    prev = self.prev_landmarks_2d[i]
                    landmarks_2d[i]["x"] = alpha * landmarks_2d[i]["x"] + (1 - alpha) * prev["x"]
                    landmarks_2d[i]["y"] = alpha * landmarks_2d[i]["y"] + (1 - alpha) * prev["y"]
                    landmarks_2d[i]["z"] = alpha * landmarks_2d[i]["z"] + (1 - alpha) * prev["z"]
                    landmarks_2d[i]["pixel_x"] = int(landmarks_2d[i]["x"] * width)
                    landmarks_2d[i]["pixel_y"] = int(landmarks_2d[i]["y"] * height)

            self.prev_landmarks_2d = landmarks_2d

            return {
                "landmarks_2d": landmarks_2d,
                "landmarks_3d": landmarks_3d,
                "raw_results": results
            }
        except Exception as e:
            logger.error(f"Error processing frame landmarks: {e}")
            return None

    def close(self):
        if self.pose and hasattr(self.pose, "close"):
            self.pose.close()
