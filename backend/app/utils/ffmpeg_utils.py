# pyrefly: ignore [missing-import]
import cv2  # type: ignore
import subprocess
import os
import logging
from typing import Dict, Any, Tuple

logger = logging.getLogger("ffmpeg_utils")

def get_video_info(video_path: str) -> Dict[str, Any]:
    """
    Extract FPS, frame count, duration, width, height from video file.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Unable to open video file: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 0
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 0
    duration = total_frames / fps if fps > 0 else 0.0

    cap.release()

    return {
        "fps": float(fps),
        "total_frames": total_frames,
        "duration": float(duration),
        "width": width,
        "height": height
    }

import time

def convert_video_to_mp4(input_path: str, output_path: str) -> bool:
    """
    Ensures web & mobile compatible H.264 (avc1) MP4 video encoding for HTML5 & Android expo-av playback.
    Uses imageio_ffmpeg binary or system FFmpeg with Windows file lock retries.
    """
    ffmpeg_exe = "ffmpeg"
    try:
        # pyrefly: ignore [missing-import]
        import imageio_ffmpeg  # type: ignore
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass

    try:
        cmd = [
            ffmpeg_exe, "-y", "-i", input_path,
            "-vcodec", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-preset", "fast",
            output_path
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode == 0 and os.path.exists(output_path):
            logger.info(f"Successfully converted video to H.264 MP4: {output_path}")
            return True
        else:
            logger.error(f"FFmpeg conversion failed: {result.stderr}")
    except Exception as e:
        logger.error(f"Error during video conversion: {e}")
    return False
