import uuid
from datetime import datetime
# pyrefly: ignore [missing-import]
from sqlalchemy import Column, String, Float, Integer, ForeignKey, DateTime, JSON, Text  # type: ignore
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import relationship  # type: ignore
from app.core.database import Base

class Video(Base):
    __tablename__ = "videos"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size_bytes = Column(Integer, nullable=True)
    status = Column(String, default="PENDING")  # PENDING, PROCESSING, COMPLETED, FAILED
    movement_profile = Column(String, default="GENERAL") # GENERAL, CRICKET, FITNESS_SQUAT, PHYSIOTHERAPY, INDUSTRIAL_SAFETY
    batting_stance = Column(String, default="AUTO") # AUTO, RIGHT, LEFT — used to orient the AI Coach shot-direction estimate
    error_message = Column(Text, nullable=True)
    
    duration = Column(Float, nullable=True)
    fps = Column(Float, nullable=True)
    total_frames = Column(Integer, nullable=True)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="videos")
    analysis = relationship("AnalysisReport", back_populates="video", uselist=False, cascade="all, delete-orphan")


class AnalysisReport(Base):
    __tablename__ = "analysis_reports"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    video_id = Column(String, ForeignKey("videos.id"), nullable=False, unique=True)
    
    overlay_video_path = Column(String, nullable=True)
    
    # Movement Scores (0 - 100)
    stability_score = Column(Float, nullable=False)
    balance_score = Column(Float, nullable=False)
    symmetry_score = Column(Float, nullable=False)
    mobility_score = Column(Float, nullable=False)
    overall_score = Column(Float, nullable=False)

    # Detailed structured JSON report
    report_json = Column(JSON, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    video = relationship("Video", back_populates="analysis")
