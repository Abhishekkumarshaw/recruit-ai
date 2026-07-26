"""
File Storage Service

Abstracts file storage operations behind a common interface.
Supports local filesystem and AWS S3 backends.
"""

import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import UploadFile

from app.config import get_settings

settings = get_settings()


class StorageService:
    """Handles file upload, retrieval, and deletion."""

    def __init__(self):
        self.backend = settings.STORAGE_BACKEND
        self.local_path = Path(settings.STORAGE_LOCAL_PATH)

        if self.backend == "local":
            self.local_path.mkdir(parents=True, exist_ok=True)

    def _generate_filename(self, original_filename: str, prefix: str = "") -> str:
        """Generate a unique filename preserving the original extension."""
        ext = Path(original_filename).suffix.lower()
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        unique_id = uuid.uuid4().hex[:8]
        prefix_part = f"{prefix}_" if prefix else ""
        return f"{prefix_part}{timestamp}_{unique_id}{ext}"

    async def upload_file(
        self,
        file: UploadFile,
        directory: str = "general",
        prefix: str = "",
        allowed_extensions: Optional[list] = None,
    ) -> str:
        """
        Upload a file to storage.

        Args:
            file: The uploaded file from FastAPI.
            directory: Subdirectory within storage (e.g., 'resumes', 'jd_files').
            prefix: Optional prefix for the filename.
            allowed_extensions: List of allowed file extensions (e.g., ['.pdf', '.docx']).

        Returns:
            The relative path to the stored file.

        Raises:
            ValueError: If file extension is not allowed.
        """
        if not file.filename:
            raise ValueError("File must have a filename")

        ext = Path(file.filename).suffix.lower()

        if allowed_extensions and ext not in allowed_extensions:
            raise ValueError(
                f"File type '{ext}' not allowed. Allowed: {allowed_extensions}"
            )

        filename = self._generate_filename(file.filename, prefix)
        relative_path = f"{directory}/{filename}"

        if self.backend == "local":
            return await self._save_local(file, relative_path)
        elif self.backend == "s3":
            return await self._save_s3(file, relative_path)
        else:
            raise ValueError(f"Unknown storage backend: {self.backend}")

    async def _save_local(self, file: UploadFile, relative_path: str) -> str:
        """Save file to local filesystem."""
        full_path = self.local_path / relative_path
        full_path.parent.mkdir(parents=True, exist_ok=True)

        content = await file.read()
        with open(full_path, "wb") as f:
            f.write(content)

        return relative_path

    async def _save_s3(self, file: UploadFile, relative_path: str) -> str:
        """Save file to AWS S3."""
        try:
            import boto3
            s3_client = boto3.client(
                "s3",
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION,
            )
            content = await file.read()
            s3_client.put_object(
                Bucket=settings.AWS_S3_BUCKET,
                Key=relative_path,
                Body=content,
                ContentType=file.content_type or "application/octet-stream",
            )
            return relative_path
        except ImportError:
            raise RuntimeError("boto3 is required for S3 storage. Install it with: pip install boto3")

    async def get_file_path(self, relative_path: str) -> str:
        """Get the full path to a stored file."""
        if self.backend == "local":
            full_path = self.local_path / relative_path
            if not full_path.exists():
                raise FileNotFoundError(f"File not found: {relative_path}")
            return str(full_path)
        elif self.backend == "s3":
            return f"s3://{settings.AWS_S3_BUCKET}/{relative_path}"
        raise ValueError(f"Unknown storage backend: {self.backend}")

    async def read_file(self, relative_path: str) -> bytes:
        """Read file content from storage."""
        if self.backend == "local":
            full_path = self.local_path / relative_path
            if not full_path.exists():
                raise FileNotFoundError(f"File not found: {relative_path}")
            with open(full_path, "rb") as f:
                return f.read()
        elif self.backend == "s3":
            import boto3
            s3_client = boto3.client(
                "s3",
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION,
            )
            response = s3_client.get_object(
                Bucket=settings.AWS_S3_BUCKET,
                Key=relative_path,
            )
            return response["Body"].read()
        raise ValueError(f"Unknown storage backend: {self.backend}")

    async def delete_file(self, relative_path: str) -> bool:
        """Delete a file from storage."""
        if self.backend == "local":
            full_path = self.local_path / relative_path
            if full_path.exists():
                os.remove(full_path)
                return True
            return False
        elif self.backend == "s3":
            import boto3
            s3_client = boto3.client(
                "s3",
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION,
            )
            s3_client.delete_object(
                Bucket=settings.AWS_S3_BUCKET,
                Key=relative_path,
            )
            return True
        return False


# Singleton instance
storage_service = StorageService()
