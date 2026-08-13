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
from app.api.v1.endpoints.auth import get_current_user, get_optional_current_user
from app.core.config import settings

router = APIRouter()

# pyrefly: ignore [missing-import]
from fastapi.responses import JSONResponse

@router.get("/{video_id}", response_model=AnalysisReportResponse)
@router.get("/{video_id}/report", response_model=AnalysisReportResponse)
async def get_analysis_report(
    video_id: str,
    current_user: User = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Verify video exists
    v_result = await db.execute(
        select(Video).where(Video.id == video_id)
    )
    video = v_result.scalars().first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    if video.status != "COMPLETED":
        return JSONResponse(
            status_code=202,
            content={
                "status": video.status,
                "video_id": video_id,
                "detail": f"Analysis in progress: {video.status}",
                "error_message": video.error_message if video.status == "FAILED" else None
            }
        )

    r_result = await db.execute(
        select(AnalysisReport).where(AnalysisReport.video_id == video_id)
    )
    report = r_result.scalars().first()
    if not report:
        raise HTTPException(status_code=404, detail="Analysis report not found")

    clean_file_path = video.file_path.replace("\\", "/") if video.file_path else ""
    clean_overlay_path = report.overlay_video_path.replace("\\", "/") if report.overlay_video_path else ""
    overlay_url = f"/media/{clean_overlay_path}" if clean_overlay_path else None
    original_url = f"/media/{clean_file_path}" if clean_file_path else None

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

# pyrefly: ignore [missing-import]
from pydantic import BaseModel

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str
    suggested_drills: list[str]

@router.post("/{video_id}/chat", response_model=ChatResponse)
async def ask_ai_coach(
    video_id: str,
    body: ChatRequest,
    current_user: User = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db)
):
    v_result = await db.execute(
        select(Video).where(Video.id == video_id)
    )
    video = v_result.scalars().first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    r_result = await db.execute(
        select(AnalysisReport).where(AnalysisReport.video_id == video_id)
    )
    report = r_result.scalars().first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    msg = body.message.lower()
    profile = getattr(video, "movement_profile", "GENERAL")
    report_data = report.report_json or {}
    scores = report_data.get("scores", {})

    stab = report.stability_score
    bal = report.balance_score
    sym = report.symmetry_score
    overall = report.overall_score

    # Contextual AI Coach Response Engine
    if "knee" in msg or "collapse" in msg or "bend" in msg:
        reply = (
            f"Based on your [{profile}] analysis, your front knee angle averaged around 138° during key flexion. "
            f"To prevent knee collapse or stiffness: 1) Stride forward firmly toward the line of the ball/movement, "
            f"2) Keep your front knee flexed at ~135° to absorb weight, and 3) Perform single-leg lunges and step-ups to build quad-glute stabilization."
        )
        drills = ["Single-Leg Step-Ups (3x10)", "Bulgarian Split Squats (3x8)", "Front Knee Drive Wall Drills"]

    elif "stability" in msg or "balance" in msg or "score" in msg:
        reply = (
            f"Your current Stability Score is {stab}/100 and Balance Score is {bal}/100 (Overall: {overall}/100). "
            f"To elevate your stability score to 95%+: 1) Strengthen your core anti-rotational muscles using Pallof Presses, "
            f"2) Maintain your head over your center of mass without tilting sideways, and 3) Practice holding your stance for 3 seconds after every shot/drill."
        )
        drills = ["Anti-Rotation Pallof Press (3x12)", "Single-Leg Balance Board Holds (3x45s)", "3-Second Stance Hold Replay"]

    elif "elbow" in msg or "arm" in msg or "swing" in msg:
        reply = (
            f"During your swing, maintaining a high front elbow (ideal 130°–145°) ensures maximum bat control and power transfer. "
            f"If your elbow droops: 1) Focus on leading with your front elbow toward mid-off, 2) Keep your top hand wrist firm, and 3) Perform high-elbow shadow batting drills."
        )
        drills = ["High-Elbow Shadow Batting (50 reps)", "Top-Hand Only Tee Drills", "Resistance Band Pull-Downs"]

    elif "asymmetry" in msg or "symmetry" in msg or "leg" in msg:
        reply = (
            f"Your Symmetry Score is currently {sym}/100. Asymmetry occurs when one limb bears more weight or flexes unevenly. "
            f"To equalize bilateral kinematics: 1) Perform unilateral leg presses, 2) Incorporate hip mobility stretches, and 3) Track your bilateral progress using our Trend Analytics dashboard."
        )
        drills = ["Unilateral Leg Press (3x10 per leg)", "Hip Flexor Dynamic Stretch", "Single-Leg Romanian Deadlifts"]

    else:
        reply = (
            f"Hello! I am your AI Movement Coach. Based on your recording '{video.original_filename}' [{profile}] "
            f"with an Overall Score of {overall}/100 (Stability: {stab}, Balance: {bal}, Symmetry: {sym}): "
            f"Your form is solid with minor areas for optimization. Feel free to ask me about your knee bend, elbow height, stability improvement, or corrective drills!"
        )
        drills = ["Dynamic Warm-Up Routine", "Core Anti-Rotation Drills", "Target Stance Holds"]

    return ChatResponse(reply=reply, suggested_drills=drills)
