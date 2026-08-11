import os
import logging
from typing import List
# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks, status  # type: ignore
# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession  # type: ignore
# pyrefly: ignore [missing-import]
from sqlalchemy import select  # type: ignore
# pyrefly: ignore [missing-import]
import cv2  # type: ignore
# pyrefly: ignore [missing-import]
import numpy as np  # type: ignore

from app.core.database import get_db, AsyncSessionLocal
from app.db.models.user import User
from app.db.models.video import Video, AnalysisReport
from app.schemas.video import VideoResponse
from app.api.v1.endpoints.auth import get_current_user, get_optional_current_user
from app.services.storage_service import storage_service
from app.services.analysis_service import AnalysisService
from app.ai.pose_extractor import PoseExtractor

logger = logging.getLogger("videos_endpoint")

router = APIRouter()

ALLOWED_EXTENSIONS = {".mp4", ".mov", ".avi"}

@router.post("/upload", response_model=VideoResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    movement_profile: str = Form("GENERAL"),
    batting_stance: str = Form("AUTO"),
    current_user: User = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db)
):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed extensions are: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Save video file
    rel_path, abs_path = await storage_service.save_upload_file(file.file, file.filename)
    file_size = os.path.getsize(abs_path) if os.path.exists(abs_path) else 0

    # Create Video DB Record
    video = Video(
        user_id=current_user.id,
        original_filename=file.filename,
        file_path=rel_path,
        file_size_bytes=file_size,
        status="PENDING",
        movement_profile=movement_profile,
        batting_stance=batting_stance
    )
    db.add(video)
    await db.commit()
    await db.refresh(video)

    # Launch AI Analysis Pipeline in background
    background_tasks.add_task(
        AnalysisService.process_video_sync,
        video.id,
        video.file_path,
        AsyncSessionLocal
    )

    return video

@router.post("/upload-multi-angle", status_code=status.HTTP_201_CREATED)
async def upload_multi_angle_videos(
    background_tasks: BackgroundTasks,
    front_file: UploadFile = File(...),
    side_file: UploadFile = File(...),
    movement_profile: str = Form("GENERAL"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    for f in [front_file, side_file]:
        ext = os.path.splitext(f.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type '{ext}'. Allowed extensions are: {', '.join(ALLOWED_EXTENSIONS)}"
            )

    # Save both camera streams
    rel_front, abs_front = await storage_service.save_upload_file(front_file.file, front_file.filename)
    rel_side, abs_side = await storage_service.save_upload_file(side_file.file, side_file.filename)

    # Create Front View Video Record
    v_front = Video(
        user_id=current_user.id,
        original_filename=f"[FRONT VIEW] {front_file.filename}",
        file_path=rel_front,
        file_size_bytes=os.path.getsize(abs_front) if os.path.exists(abs_front) else 0,
        status="PENDING",
        movement_profile=movement_profile
    )

    # Create Side View Video Record
    v_side = Video(
        user_id=current_user.id,
        original_filename=f"[SIDE VIEW] {side_file.filename}",
        file_path=rel_side,
        file_size_bytes=os.path.getsize(abs_side) if os.path.exists(abs_side) else 0,
        status="PENDING",
        movement_profile=movement_profile
    )

    db.add(v_front)
    db.add(v_side)
    await db.commit()
    await db.refresh(v_front)
    await db.refresh(v_side)

    # Launch AI Analysis Pipelines in background
    background_tasks.add_task(
        AnalysisService.process_video_sync,
        v_front.id,
        v_front.file_path,
        AsyncSessionLocal
    )
    background_tasks.add_task(
        AnalysisService.process_video_sync,
        v_side.id,
        v_side.file_path,
        AsyncSessionLocal
    )

    return {
        "message": "Dual multi-angle camera streams uploaded and processing successfully!",
        "front_video_id": v_front.id,
        "side_video_id": v_side.id,
        "movement_profile": movement_profile
    }

@router.get("", response_model=List[VideoResponse])
@router.get("/", response_model=List[VideoResponse])
async def list_user_videos(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Video).where(Video.user_id == current_user.id).order_by(Video.created_at.desc())
    )
    videos = result.scalars().all()
    return videos

@router.post("/detect-frame")
async def detect_frame(file: UploadFile = File(...)):
    """
    Lightweight live camera-preview helper (NOT the full analysis pipeline):
    given a single JPEG snapshot grabbed periodically from the camera preview
    before recording starts, runs a fast single-frame MediaPipe pose check so
    the on-screen framing HUD can show real "batsman detected & aligned"
    feedback instead of a static always-green badge.
    """
    try:
        contents = await file.read()
        np_arr = np.frombuffer(contents, np.uint8)
        frame_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if frame_bgr is None:
            return {"batsman_detected": False, "is_aligned": False, "confidence": 0.0, "message": "Could not decode frame"}

        extractor = PoseExtractor(static_image_mode=True, model_complexity=0)
        result = extractor.process_frame(frame_bgr)
        extractor.close()

        if not result:
            return {"batsman_detected": False, "is_aligned": False, "confidence": 0.0, "message": "No batsman detected in frame"}

        lm_dict = {lm["id"]: lm for lm in result["landmarks_2d"]}

        # Shoulders, hips, knees, ankles — the joints that matter for a usable
        # full-body stance shot, as opposed to just a face/hand in frame.
        key_ids = [11, 12, 23, 24, 25, 26, 27, 28]
        visible_key_landmarks = [lm_dict[i] for i in key_ids if i in lm_dict and lm_dict[i]["visibility"] > 0.5]
        visibility_ratio = len(visible_key_landmarks) / len(key_ids)

        all_landmarks = list(lm_dict.values())
        ys = [lm["y"] for lm in all_landmarks]
        xs = [lm["x"] for lm in all_landmarks]
        body_height_ratio = (max(ys) - min(ys)) if ys else 0.0
        center_x = (max(xs) + min(xs)) / 2.0 if xs else 0.5

        is_centered = 0.15 <= center_x <= 0.85
        is_well_framed = 0.30 <= body_height_ratio <= 1.0
        is_aligned = visibility_ratio >= 0.75 and is_centered and is_well_framed

        if is_aligned:
            message = "Batsman aligned in frame"
        elif visibility_ratio < 0.75 or not is_well_framed:
            message = "Step back so your full stance is visible"
        else:
            message = "Move to the center of frame"

        return {
            "batsman_detected": True,
            "is_aligned": is_aligned,
            "confidence": round(visibility_ratio, 2),
            "message": message
        }
    except Exception as e:
        logger.warning(f"detect_frame failed: {e}")
        return {"batsman_detected": False, "is_aligned": False, "confidence": 0.0, "message": "Detection error"}

@router.get("/history")
async def get_shot_history(
    current_user: User = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    AI Coach progress tracking: joins Video + AnalysisReport for the current
    user (filtered to the CRICKET movement profile) and returns a compact
    per-video summary in a single call, instead of the mobile app doing N+1
    requests against the existing per-video GET /analysis/{video_id}.
    """
    result = await db.execute(
        select(Video, AnalysisReport)
        .join(AnalysisReport, AnalysisReport.video_id == Video.id)
        .where(Video.user_id == current_user.id, Video.movement_profile == "CRICKET")
        .order_by(Video.created_at.desc())
    )
    rows = result.all()

    history = []
    for video, report in rows:
        report_data = report.report_json or {}
        shot_verdict = report_data.get("shot_verdict") or {}
        shot_class = report_data.get("shot_classification") or {}
        shots_list = report_data.get("shots") or ([shot_verdict] if shot_verdict else [])
        history.append({
            "video_id": video.id,
            "created_at": video.created_at,
            "shot_type": shot_class.get("shot_type"),
            "verdict": shot_verdict.get("verdict"),
            "composite_score": shot_verdict.get("composite_score"),
            "shot_direction_label": shot_verdict.get("shot_direction_label"),
            "shot_count": len(shots_list),
            "overlay_video_path": report.overlay_video_path,
        })
    return history

@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Video).where(Video.id == video_id, Video.user_id == current_user.id)
    )
    video = result.scalars().first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video
