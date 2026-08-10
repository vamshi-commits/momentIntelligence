# pose_estimator.py – wrapper around MediaPipe Pose for batch processing
# pyrefly: ignore [missing-import]
import cv2
# pyrefly: ignore [missing-import]
import mediapipe as mp
from typing import List, Dict, Any

class PoseEstimator:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(static_image_mode=False,
                                      model_complexity=1,
                                      enable_segmentation=False,
                                      min_detection_confidence=0.5,
                                      min_tracking_confidence=0.5)

    def process_frame(self, frame: cv2.Mat) -> List[Dict[str, Any]]:
        """Run MediaPipe Pose on a single BGR frame and return list of landmark dicts.
        Each dict contains: id, pixel_x, pixel_y, presence, etc.
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb)
        landmarks = []
        if results.pose_landmarks:
            h, w, _ = frame.shape
            for idx, lm in enumerate(results.pose_landmarks.landmark):
                landmarks.append({
                    "id": idx,
                    "pixel_x": int(lm.x * w),
                    "pixel_y": int(lm.y * h),
                    "visibility": lm.visibility,
                })
        return landmarks

    def run(self, frames: List[cv2.Mat]) -> List[List[Dict[str, Any]]]:
        """Process a list of frames and return a list of landmarks per frame."""
        return [self.process_frame(f) for f in frames]
