import os
from typing import List
# pyrefly: ignore [missing-import]
from pydantic_settings import BaseSettings  # type: ignore

class Settings(BaseSettings):
    PROJECT_NAME: str = "Moment Intelligence"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "moment-intelligence-secret-key-change-in-production-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./moment_intelligence.db"

    # Storage Settings
    STORAGE_TYPE: str = "local"  # "local" or "s3"
    MEDIA_DIR: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "media")
    S3_BUCKET_NAME: str = ""
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "us-east-1"

    # Allowed CORS Origins
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "*",
    ]

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()

# Ensure media directory exists
os.makedirs(settings.MEDIA_DIR, exist_ok=True)
os.makedirs(os.path.join(settings.MEDIA_DIR, "uploads"), exist_ok=True)
os.makedirs(os.path.join(settings.MEDIA_DIR, "processed"), exist_ok=True)
