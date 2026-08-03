# pyrefly: ignore [missing-import]
from pydantic import BaseModel  # type: ignore
from datetime import datetime
from typing import Optional, Any, Dict, List

class VideoBase(BaseModel):
    original_filename: str

class VideoResponse(BaseModel):
    id: str
    user_id: str
    original_filename: str
    file_path: str
    file_size_bytes: Optional[int] = None
    status: str
    movement_profile: Optional[str] = "GENERAL"
    error_message: Optional[str] = None
    duration: Optional[float] = None
    fps: Optional[float] = None
    total_frames: Optional[int] = None
    width: Optional[int] = None
    height: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class MovementScores(BaseModel):
    stability: float
    balance: float
    symmetry: float
    mobility: float
    overall: float

class JointAngleSample(BaseModel):
    frame: int
    timestamp_sec: float
    left_elbow: float
    right_elbow: float
    left_knee: float
    right_knee: float
    left_hip: float
    right_hip: float
    left_shoulder: float
    right_shoulder: float

class AnalysisReportResponse(BaseModel):
    id: str
    video_id: str
    original_video_url: Optional[str] = None
    overlay_video_url: Optional[str] = None
    stability_score: float
    balance_score: float
    symmetry_score: float
    mobility_score: float
    overall_score: float
    report_json: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True
