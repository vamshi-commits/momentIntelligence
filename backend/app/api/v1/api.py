# pyrefly: ignore [missing-import]
from fastapi import APIRouter  # type: ignore
from app.api.v1.endpoints import auth, videos, analysis

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(videos.router, prefix="/videos", tags=["Videos"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["Analysis & Reports"])
