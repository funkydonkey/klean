"""Storage service for image uploads."""
import io
from pathlib import Path

import boto3
from botocore.exceptions import ClientError
from fastapi import UploadFile
from PIL import Image

from app.core.config import settings


class StorageService:
    """Service for handling image storage."""

    def __init__(self) -> None:
        """Initialize storage service."""
        self.s3_client = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION,
            endpoint_url=settings.S3_ENDPOINT_URL,  # For MinIO local dev
        )
        self.bucket_name = settings.S3_BUCKET_NAME

    def validate_file(self, file: UploadFile) -> bool:
        """Validate uploaded file."""
        if not file.filename:
            return False

        # Check file extension
        ext = Path(file.filename).suffix.lower().lstrip(".")
        if ext not in settings.ALLOWED_EXTENSIONS:
            return False

        # Check file size (if available)
        if file.size and file.size > settings.MAX_UPLOAD_SIZE:
            return False

        return True

    async def upload_image(self, file: UploadFile, analysis_id: str) -> str:
        """Upload image to S3."""
        try:
            # Read file content
            content = await file.read()

            # Generate S3 key
            ext = Path(file.filename or "image.jpg").suffix
            key = f"analyses/{analysis_id}/original{ext}"

            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=content,
                ContentType=file.content_type or "image/jpeg",
            )

            # Generate URL
            url = self._generate_url(key)

            # Reset file pointer
            await file.seek(0)

            return url

        except ClientError as e:
            raise Exception(f"Failed to upload image: {str(e)}")

    async def create_thumbnail(self, file: UploadFile, analysis_id: str) -> str:
        """Create and upload thumbnail."""
        try:
            # Read and process image
            content = await file.read()
            image = Image.open(io.BytesIO(content))

            # Create thumbnail (max 300x300)
            image.thumbnail((300, 300), Image.Resampling.LANCZOS)

            # Convert to bytes
            thumb_bytes = io.BytesIO()
            image.save(thumb_bytes, format="JPEG", quality=85)
            thumb_bytes.seek(0)

            # Generate S3 key
            key = f"analyses/{analysis_id}/thumbnail.jpg"

            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=thumb_bytes.getvalue(),
                ContentType="image/jpeg",
            )

            # Generate URL
            url = self._generate_url(key)

            # Reset file pointer
            await file.seek(0)

            return url

        except Exception as e:
            raise Exception(f"Failed to create thumbnail: {str(e)}")

    def _generate_url(self, key: str) -> str:
        """Generate public URL for S3 object."""
        if settings.S3_ENDPOINT_URL:
            # For MinIO local dev
            return f"{settings.S3_ENDPOINT_URL}/{self.bucket_name}/{key}"
        else:
            # For AWS S3
            return f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"

    async def download_image(self, url: str) -> bytes:
        """Download image from S3."""
        try:
            # Extract key from URL
            key = url.split(f"{self.bucket_name}/")[-1]

            # Download from S3
            response = self.s3_client.get_object(Bucket=self.bucket_name, Key=key)
            return response["Body"].read()

        except ClientError as e:
            raise Exception(f"Failed to download image: {str(e)}")
