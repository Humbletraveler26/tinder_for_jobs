from google.cloud import storage
from app.core.config import settings
from typing import BinaryIO
import uuid
from datetime import datetime


class GCSService:
    """Google Cloud Storage service"""

    def __init__(self):
        self.client = storage.Client(project=settings.GCP_PROJECT_ID)
        self.bucket = self.client.bucket(settings.GCS_BUCKET_NAME)

    def upload_base_cv(self, file: BinaryIO, user_id: int, filename: str) -> str:
        """
        Upload a base CV to GCS

        Args:
            file: File object
            user_id: User ID
            filename: Original filename

        Returns:
            GCS path to the uploaded file
        """
        # Generate unique filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        file_extension = filename.split('.')[-1]
        blob_name = f"base-cvs/user_{user_id}/{timestamp}_{uuid.uuid4().hex[:8]}.{file_extension}"

        # Upload to GCS
        blob = self.bucket.blob(blob_name)
        blob.upload_from_file(file, content_type=self._get_content_type(file_extension))

        return f"gs://{settings.GCS_BUCKET_NAME}/{blob_name}"

    def upload_generated_cv(
        self,
        content: bytes,
        user_id: int,
        job_id: int,
        format: str = "pdf"
    ) -> str:
        """
        Upload a generated CV to GCS

        Args:
            content: CV content as bytes
            user_id: User ID
            job_id: Job ID
            format: File format (default: pdf)

        Returns:
            GCS path to the uploaded file
        """
        # Generate unique filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        blob_name = f"generated-cvs/user_{user_id}/job_{job_id}/{timestamp}_{uuid.uuid4().hex[:8]}.{format}"

        # Upload to GCS
        blob = self.bucket.blob(blob_name)
        blob.upload_from_string(content, content_type=self._get_content_type(format))

        return f"gs://{settings.GCS_BUCKET_NAME}/{blob_name}"

    def download_file(self, gcs_path: str) -> bytes:
        """
        Download a file from GCS

        Args:
            gcs_path: GCS path (e.g., gs://bucket/path/to/file)

        Returns:
            File content as bytes
        """
        # Parse GCS path
        path_parts = gcs_path.replace("gs://", "").split("/", 1)
        blob_name = path_parts[1]

        # Download from GCS
        blob = self.bucket.blob(blob_name)
        return blob.download_as_bytes()

    def get_signed_url(self, gcs_path: str, expiration_minutes: int = 60) -> str:
        """
        Generate a signed URL for a file

        Args:
            gcs_path: GCS path
            expiration_minutes: URL expiration time in minutes

        Returns:
            Signed URL
        """
        from datetime import timedelta

        path_parts = gcs_path.replace("gs://", "").split("/", 1)
        blob_name = path_parts[1]

        blob = self.bucket.blob(blob_name)
        url = blob.generate_signed_url(
            version="v4",
            expiration=timedelta(minutes=expiration_minutes),
            method="GET",
        )

        return url

    @staticmethod
    def _get_content_type(file_extension: str) -> str:
        """Get content type based on file extension"""
        content_types = {
            "pdf": "application/pdf",
            "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "doc": "application/msword",
            "txt": "text/plain",
        }
        return content_types.get(file_extension.lower(), "application/octet-stream")


# Singleton instance
gcs_service = GCSService()
