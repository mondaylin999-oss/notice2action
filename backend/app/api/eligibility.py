from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_owned_document
from app.database.session import get_db
from app.models import User
from app.schemas.document import EligibilityRequest
from app.services.eligibility.analyzer import analyze_eligibility

router = APIRouter(prefix="/api/documents", tags=["eligibility"])


@router.post("/{document_id}/eligibility")
def run_eligibility(
    document_id: str,
    payload: EligibilityRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    document = get_owned_document(document_id, user, db)
    if not document.analysis or not document.analysis.structured_information:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis is not available yet")
    profile = {}
    if user.profile:
        profile = {
            "education_level": user.profile.education_level,
            "academic_year": user.profile.academic_year,
            "field_of_study": user.profile.field_of_study,
            "country": user.profile.country,
            "age": user.profile.age,
            "gpa": user.profile.gpa,
        }
    language = payload.output_language or user.preferred_language
    report = analyze_eligibility(document.analysis.structured_information, profile, language)
    document.analysis.eligibility_report = report
    db.commit()
    return report
