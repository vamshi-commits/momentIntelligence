from app.core.config import settings
import os
from contextlib import asynccontextmanager
# pyrefly: ignore [missing-import]
from fastapi import FastAPI
# pyrefly: ignore [missing-import]
from fastapi.middleware.cors import CORSMiddleware
# pyrefly: ignore [missing-import]
from fastapi.staticfiles import StaticFiles

from app.core.database import engine
from app.db.base import Base
# pyrefly: ignore [missing-import]
from app.api.v1.api import api_router

# pyrefly: ignore [missing-import]
from sqlalchemy import text  # type: ignore

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB tables on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        try:
            await conn.execute(text("ALTER TABLE videos ADD COLUMN movement_profile VARCHAR DEFAULT 'GENERAL'"))
        except Exception:
            pass
        try:
            await conn.execute(text("ALTER TABLE videos ADD COLUMN batting_stance VARCHAR DEFAULT 'AUTO'"))
        except Exception:
            pass
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Robust CORS Configuration for Web (3000, 3001) & Mobile Devices
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount media directory for original uploaded video streaming
app.mount("/media", StaticFiles(directory=settings.MEDIA_DIR), name="media")

# Include API Router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "project": settings.PROJECT_NAME,
        "status": "operational",
        "docs": "/docs",
        "api_v1": settings.API_V1_STR
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
