# video_io utility – load and write videos with OpenCV
# pyrefly: ignore [missing-import]
import cv2
import os
from typing import List, Tuple

def load_frames(video_path: str) -> Tuple[List[cv2.Mat], float]:
    """Load all frames from a video file.
    Returns a list of frames (BGR numpy arrays) and the fps of the video.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Unable to open video: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
    cap.release()
    return frames, fps

def write_video(frames: List[cv2.Mat], out_path: str, fps: float) -> None:
    """Write a list of BGR frames to an MP4 video using H.264 codec.
    The function creates parent directories if they do not exist.
    """
    if not frames:
        raise ValueError("No frames to write")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    height, width, _ = frames[0].shape
    fourcc = cv2.VideoWriter_fourcc(*"avc1")  # H.264 compatible with Expo-AV
    writer = cv2.VideoWriter(out_path, fourcc, fps, (width, height))
    for f in frames:
        writer.write(f)
    writer.release()
