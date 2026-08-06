import os
from typing import List
# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks, status  # type: ignore
# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession  # type: ignore
# pyrefly: ignore [missing-import]
from sqlalchemy import select  # type: ignore

from app.core.database import get_db, AsyncSessionLocal
from app.db.models.user import User
from app.db.models.video import Video
from app.schemas.video import VideoResponse
from app.api.v1.endpoints.auth import get_current_user, get_optional_current_user
from app.services.storage_service import storage_service
from app.services.analysis_service import AnalysisService

router = APIRouter()

ALLOWED_EXTENSIONS = {".mp4", ".mov", ".avi"}

@router.post("/upload", response_model=VideoResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    movement_profile: str = Form("GENERAL"),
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
        movement_profile=movement_profile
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
