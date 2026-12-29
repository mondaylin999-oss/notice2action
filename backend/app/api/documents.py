from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.core.deps import get_current_user, get_owned_document
from app.database import session as session_module
from app.database.session import get_db
from app.models import Document, User
from app.schemas.common import MessageResponse
from app.schemas.document import DocumentDetailResponse, DocumentResponse
from app.services.activity import log_activity
from app.services.document.processor import process_document
from app.services.document.storage import resolve_stored_path, store_upload, validate_upload

router = APIRouter(prefix="/api/documents", tags=["documents"])


def _to_response(document: Document) -> DocumentResponse:
    return DocumentResponse(
        id=document.id,
        title=document.title,
        original_filename=document.original_filename,
        file_type=document.file_type,
        file_size=document.file_size,
        category=document.category,
        processing_status=document.processing_status,
        processing_error=document.processing_error,
        page_count=document.page_count,
        analysis_mode=document.analysis_mode,
        uploaded_at=document.uploaded_at,
        action_count=len(document.actions or []),
    )


def _run_processing(document_id: str) -> None:
    db = session_module.SessionLocal()
    try:
        process_document(db, document_id)
    except Exception:
        pass
    finally:
        db.close()


@router.post("/upload", response_model=list[DocumentResponse], status_code=status.HTTP_201_CREATED)
async def upload_documents(
    background_tasks: BackgroundTasks,
    files: list[UploadFile] = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[DocumentResponse]:
    if not files:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No files uploaded")
    created: list[Document] = []
    for file in files:
        data = await file.read()
        original = validate_upload(file, len(data))
        path, file_type = store_upload(user.id, original, data)
        document = Document(
            user_id=user.id,
            title=original.rsplit(".", 1)[0],
            original_filename=original,
            file_path=path,
            file_type=file_type,
            file_size=len(data),
            processing_status="uploaded",
            analysis_mode=get_settings().analysis_mode,
        )
        db.add(document)
        db.flush()
        log_activity(db, user.id, "document_uploaded", f"Uploaded {original}", document.id)
        created.append(document)
    db.commit()
    for document in created:
        db.refresh(document)
        background_tasks.add_task(_run_processing, document.id)
    return [_to_response(document) for document in created]


@router.get("", response_model=list[DocumentResponse])
def list_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[DocumentResponse]:
    query = (
        db.query(Document)
        .options(joinedload(Document.actions))
        .filter(Document.user_id == user.id)
        .order_by(Document.uploaded_at.desc())
    )
    documents = query.offset((page - 1) * page_size).limit(page_size).all()
    return [_to_response(document) for document in documents]


@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_document(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DocumentDetailResponse:
    document = (
        db.query(Document)
        .options(joinedload(Document.actions), joinedload(Document.pages))
        .filter(Document.id == document_id, Document.user_id == user.id)
        .first()
    )
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    base = _to_response(document)
    return DocumentDetailResponse(
        **base.model_dump(),
        pages=[{"page_number": page.page_number, "extracted_text": page.extracted_text} for page in document.pages],
    )


@router.delete("/{document_id}", response_model=MessageResponse)
def delete_document(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    document = get_owned_document(document_id, user, db)
    try:
        path = resolve_stored_path(document.file_path)
        path.unlink(missing_ok=True)
    except HTTPException:
        pass
    db.delete(document)
    log_activity(db, user.id, "document_deleted", f"Deleted {document.title}")
    db.commit()
    return MessageResponse(message="Document deleted")


@router.get("/{document_id}/download")
def download_document(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    document = get_owned_document(document_id, user, db)
    path = resolve_stored_path(document.file_path)
    return FileResponse(path, filename=document.original_filename)
