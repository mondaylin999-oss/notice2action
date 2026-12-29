from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.deps import get_current_user
from app.database.session import get_db
from app.models import Document, User
from app.schemas.document import DocumentResponse
from app.services.activity import log_activity
from app.services.document.storage import store_upload
from app.api.documents import _run_processing, _to_response

router = APIRouter(prefix="/api/samples", tags=["samples"])

SAMPLE_FILES = [
    "scholarship_announcement.pdf",
    "internship_announcement.pdf",
    "university_examination_notice.pdf",
]


def _sample_dir() -> Path:
    return Path(__file__).resolve().parents[3] / "sample_documents"


@router.get("")
def list_samples() -> list[dict]:
    directory = _sample_dir()
    items = []
    for name in SAMPLE_FILES:
        path = directory / name
        items.append({"filename": name, "available": path.exists()})
    return items


@router.post("/{filename}", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def import_sample(
    filename: str,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentResponse:
    if filename not in SAMPLE_FILES:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sample document not found")
    path = _sample_dir() / filename
    if not path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sample document is missing")
    data = path.read_bytes()
    stored, file_type = store_upload(user.id, filename, data)
    document = Document(
        user_id=user.id,
        title=filename.rsplit(".", 1)[0].replace("_", " ").title(),
        original_filename=filename,
        file_path=stored,
        file_type=file_type,
        file_size=len(data),
        processing_status="uploaded",
        analysis_mode=get_settings().analysis_mode,
    )
    db.add(document)
    db.flush()
    log_activity(db, user.id, "sample_imported", f"Imported sample {filename}", document.id)
    db.commit()
    db.refresh(document)
    background_tasks.add_task(_run_processing, document.id)
    return _to_response(document)
