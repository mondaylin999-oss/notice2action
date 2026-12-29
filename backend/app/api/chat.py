from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.deps import get_current_user, get_owned_document
from app.database.session import get_db
from app.models import ChatMessage, ChatSession, User
from app.schemas.document import ChatMessageResponse, ChatRequest
from app.services.activity import log_activity
from app.services.ai.provider import AIProvider, AIProviderError
from app.services.demo.analysis import demo_chat_answer
from app.services.eligibility.analyzer import analyze_eligibility
from app.services.rag.retriever import retrieve_chunks

router = APIRouter(prefix="/api/documents", tags=["chat"])


def _profile_dict(user: User) -> dict:
    if not user.profile:
        return {}
    return {
        "education_level": user.profile.education_level,
        "academic_year": user.profile.academic_year,
        "field_of_study": user.profile.field_of_study,
        "country": user.profile.country,
        "age": user.profile.age,
        "gpa": user.profile.gpa,
    }


@router.post("/{document_id}/chat", response_model=ChatMessageResponse)
def chat_with_document(
    document_id: str,
    payload: ChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChatMessage:
    document = get_owned_document(document_id, user, db)
    if document.processing_status != "completed":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Document analysis is not complete")
    language = payload.output_language or user.preferred_language
    session = (
        db.query(ChatSession)
        .filter(ChatSession.document_id == document.id, ChatSession.user_id == user.id)
        .order_by(ChatSession.created_at.desc())
        .first()
    )
    if not session:
        session = ChatSession(document_id=document.id, user_id=user.id, title=document.title)
        db.add(session)
        db.flush()

    db.add(ChatMessage(session_id=session.id, role="user", content=payload.message, analysis_mode=document.analysis_mode))
    evidence = retrieve_chunks(db, document.id, payload.message)
    citations = [
        {"page_number": item["page_number"], "excerpt": item["excerpt"], "score": item["score"]}
        for item in evidence
    ]
    eligibility = None
    if document.analysis and document.analysis.structured_information:
        eligibility = analyze_eligibility(document.analysis.structured_information, _profile_dict(user), language)

    provider = AIProvider()
    mode = get_settings().analysis_mode
    answer = None
    if provider.live:
        try:
            answer = provider.answer_question(payload.message, evidence, _profile_dict(user), language)
            mode = "live"
        except AIProviderError:
            answer = None
            mode = "demo"
    if not answer:
        answer = demo_chat_answer(payload.message, evidence, language, eligibility)
        mode = "demo"

    message = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=answer,
        citations=citations,
        analysis_mode=mode,
    )
    db.add(message)
    log_activity(db, user.id, "chat", f"Asked a question about {document.title}", document.id)
    db.commit()
    db.refresh(message)
    return message


@router.get("/{document_id}/chat/history", response_model=list[ChatMessageResponse])
def chat_history(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ChatMessage]:
    document = get_owned_document(document_id, user, db)
    session = (
        db.query(ChatSession)
        .filter(ChatSession.document_id == document.id, ChatSession.user_id == user.id)
        .order_by(ChatSession.created_at.desc())
        .first()
    )
    if not session:
        return []
    return (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
