import os
# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, HTTPException  # type: ignore
# pyrefly: ignore [missing-import]
from fastapi.responses import FileResponse  # type: ignore
# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession  # type: ignore
# pyrefly: ignore [missing-import]
from sqlalchemy import select  # type: ignore

from app.core.database import get_db
from app.db.models.user import User
from app.db.models.video import Video, AnalysisReport
from app.schemas.video import AnalysisReportResponse
from app.api.v1.endpoints.auth import get_current_user
from app.core.config import settings

router = APIRouter()

@router.get("/{video_id}/report", response_model=AnalysisReportResponse)
async def get_analysis_report(
    video_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Verify video belongs to user
    v_result = await db.execute(
        select(Video).where(Video.id == video_id, Video.user_id == current_user.id)
    )
    video = v_result.scalars().first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    if video.status != "COMPLETED":
        raise HTTPException(
            status_code=400,
            detail=f"Analysis is not completed yet. Current status: {video.status}"
        )

    r_result = await db.execute(
        select(AnalysisReport).where(AnalysisReport.video_id == video_id)
    )
    report = r_result.scalars().first()
    if not report:
        raise HTTPException(status_code=404, detail="Analysis report not found")

    overlay_url = f"{settings.API_V1_STR}/analysis/{video_id}/overlay" if report.overlay_video_path else None
    original_url = f"/media/{video.file_path}" if video.file_path else None

    return AnalysisReportResponse(
        id=report.id,
        video_id=report.video_id,
        original_video_url=original_url,
        overlay_video_url=overlay_url,
        stability_score=report.stability_score,
        balance_score=report.balance_score,
        symmetry_score=report.symmetry_score,
        mobility_score=report.mobility_score,
        overall_score=report.overall_score,
        report_json=report.report_json,
        created_at=report.created_at
    )

@router.get("/{video_id}/overlay")
async def get_overlay_video(
    video_id: str,
    db: AsyncSession = Depends(get_db)
):
    r_result = await db.execute(
        select(AnalysisReport).where(AnalysisReport.video_id == video_id)
    )
    report = r_result.scalars().first()
    if not report or not report.overlay_video_path:
        raise HTTPException(status_code=404, detail="Overlay video not found")

    abs_path = os.path.join(settings.MEDIA_DIR, report.overlay_video_path)
    if not os.path.exists(abs_path):
        raise HTTPException(status_code=404, detail="Overlay video file missing from disk")

    return FileResponse(abs_path, media_type="video/mp4", filename=f"overlay_{video_id}.mp4")
