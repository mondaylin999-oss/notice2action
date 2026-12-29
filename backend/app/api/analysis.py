from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_owned_document
from app.database import session as session_module
from app.database.session import get_db
from app.models import User
from app.schemas.document import AnalysisResponse, AnalyzeRequest
from app.services.document.processor import process_document

router = APIRouter(prefix="/api/documents", tags=["analysis"])


def _run_processing(document_id: str, language: str | None) -> None:
    db = session_module.SessionLocal()
    try:
        process_document(db, document_id, language)
    except Exception:
        pass
    finally:
        db.close()


@router.post("/{document_id}/analyze", response_model=AnalysisResponse)
def analyze_document(
    document_id: str,
    payload: AnalyzeRequest,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisResponse:
    document = get_owned_document(document_id, user, db)
    if document.processing_status not in {"completed", "failed", "uploaded"}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Document is already being processed")
    document.processing_status = "uploaded"
    db.commit()
    background_tasks.add_task(_run_processing, document.id, payload.output_language)
    if document.analysis:
        return document.analysis
    return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content={"detail": "Analysis started"})


@router.get("/{document_id}/analysis", response_model=AnalysisResponse)
def get_analysis(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisResponse:
    document = get_owned_document(document_id, user, db)
    if not document.analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis is not available yet")
    return document.analysis


@router.get("/{document_id}/summary")
def get_summary(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    document = get_owned_document(document_id, user, db)
    if not document.analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis is not available yet")
    return {
        "summary": document.analysis.summary,
        "detailed_summary": document.analysis.detailed_summary,
        "analysis_mode": document.analysis.analysis_mode,
        "output_language": document.analysis.output_language,
    }
