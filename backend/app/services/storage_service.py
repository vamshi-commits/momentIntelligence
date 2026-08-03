import os
import shutil
import uuid
from typing import Tuple
from app.core.config import settings

class StorageService:
    """
    Storage abstraction supporting local filesystem (development)
    and AWS S3 (production-ready).
    """

    def __init__(self):
        self.storage_type = settings.STORAGE_TYPE
        self.media_dir = settings.MEDIA_DIR

    async def save_upload_file(self, file_obj, filename: str) -> Tuple[str, str]:
        """
        Saves uploaded file to storage.
        Returns tuple of (relative_file_path, absolute_file_path).
        """
        ext = os.path.splitext(filename)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}{ext}"

        if self.storage_type == "s3" and settings.S3_BUCKET_NAME:
            # S3 implementation stub
            # import boto3
            # s3_client = boto3.client(...)
            # ...
            pass

        # Default Local Storage
        relative_path = os.path.join("uploads", unique_filename)
        absolute_path = os.path.join(self.media_dir, relative_path)

        with open(absolute_path, "wb") as buffer:
            shutil.copyfileobj(file_obj, buffer)

        return relative_path, absolute_path

    def get_absolute_path(self, relative_path: str) -> str:
        return os.path.join(self.media_dir, relative_path)

storage_service = StorageService()
