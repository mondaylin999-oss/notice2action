import re
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "image/png",
    "image/jpeg",
    "application/octet-stream",
}
SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]+")


def sanitize_filename(filename: str) -> str:
    name = Path(filename).name
    cleaned = SAFE_NAME.sub("_", name).strip("._")
    return cleaned or "document"


def validate_upload(file: UploadFile, size: int) -> str:
    settings = get_settings()
    if size <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty files are not allowed")
    if size > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the {settings.max_file_size_mb} MB limit",
        )
    original = sanitize_filename(file.filename or "document")
    extension = Path(original).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Upload PDF, DOCX, PNG, or JPG.",
        )
    content_type = (file.content_type or "").lower()
    if content_type and content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported content type")
    return original


def store_upload(user_id: str, original_filename: str, data: bytes) -> tuple[str, str]:
    settings = get_settings()
    user_dir = settings.upload_path / user_id
    user_dir.mkdir(parents=True, exist_ok=True)
    extension = Path(original_filename).suffix.lower()
    stored_name = f"{uuid.uuid4().hex}{extension}"
    destination = (user_dir / stored_name).resolve()
    if settings.upload_path.resolve() not in destination.parents and destination.parent != user_dir.resolve():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid storage path")
    destination.write_bytes(data)
    return str(destination), extension.lstrip(".")


def resolve_stored_path(file_path: str) -> Path:
    settings = get_settings()
    path = Path(file_path).resolve()
    upload_root = settings.upload_path.resolve()
    if upload_root not in path.parents and path != upload_root:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid file path")
    if not path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stored file not found")
    return path
