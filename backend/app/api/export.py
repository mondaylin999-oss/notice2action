from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models import Document, User
from app.services.export.reports import export_json, export_pdf

router = APIRouter(prefix="/api/documents", tags=["export"])


def _load_document(document_id: str, user: User, db: Session) -> Document:
    document = (
        db.query(Document)
        .options(joinedload(Document.analysis), joinedload(Document.actions), joinedload(Document.deadlines))
        .filter(Document.id == document_id, Document.user_id == user.id)
        .first()
    )
    if not document:
        from fastapi import HTTPException, status

        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    return document


@router.get("/{document_id}/export/json")
def export_document_json(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    document = _load_document(document_id, user, db)
    data = export_json(document)
    filename = f"{document.title.replace(' ', '_')}_analysis.json"
    return Response(
        content=data,
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{document_id}/export/pdf")
def export_document_pdf(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    document = _load_document(document_id, user, db)
    data = export_pdf(document)
    filename = f"{document.title.replace(' ', '_')}_analysis.pdf"
    return Response(
        content=data,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
