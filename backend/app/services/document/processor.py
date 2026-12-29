from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import ActionItem, Deadline, Document, DocumentAnalysis, DocumentChunk, DocumentPage, User
from app.services.activity import log_activity, notify
from app.services.ai.provider import AIProvider, AIProviderError
from app.services.demo.analysis import build_local_analysis
from app.services.document.extractor import ExtractionError, extract_pages
from app.services.eligibility.analyzer import analyze_eligibility
from app.services.extraction.dates import extract_dates_from_pages, is_urgent, parse_date_value
from app.services.extraction.structured import extract_structured_information, missing_information
from app.services.rag.chunker import chunk_pages
from app.services.rag.embeddings import embed_texts


PIPELINE = [
    "uploaded",
    "extracting",
    "classifying",
    "analyzing",
    "extracting_information",
    "generating_actions",
    "completed",
]


def process_document(db: Session, document_id: str, output_language: str | None = None) -> Document:
    document = db.get(Document, document_id)
    if not document:
        raise ValueError("Document not found")
    user = db.get(User, document.user_id)
    language = output_language or (user.preferred_language if user else "en")
    settings = get_settings()
    document.analysis_mode = settings.analysis_mode

    try:
        _set_status(db, document, "extracting")
        pages = extract_pages(document.file_path, document.file_type)
        _replace_pages(db, document, pages)
        document.page_count = len(pages)

        _set_status(db, document, "classifying")
        dates = extract_dates_from_pages(pages)

        _set_status(db, document, "analyzing")
        analysis_payload = _analyze(pages, dates, language)

        _set_status(db, document, "extracting_information")
        structured = analysis_payload.get("structured_information") or extract_structured_information(pages, dates)
        analysis_payload["structured_information"] = structured
        analysis_payload["missing_information"] = analysis_payload.get("missing_information") or missing_information(structured)

        _set_status(db, document, "generating_actions")
        _store_chunks(db, document, pages)
        _store_analysis(db, document, analysis_payload, language)
        _store_actions(db, document, analysis_payload.get("actions") or [])
        _store_deadlines(db, document, dates)
        _store_eligibility(db, document, user, structured, language)

        document.category = analysis_payload.get("category") or "unknown"
        document.title = _document_title(document, structured)
        _set_status(db, document, "completed")
        log_activity(db, document.user_id, "analysis_completed", f"Analyzed {document.title}", document.id)
        notify(db, document.user_id, "Analysis completed", f"{document.title} is ready to review.")
        db.commit()
        db.refresh(document)
        return document
    except (ExtractionError, AIProviderError, Exception) as exc:
        document.processing_status = "failed"
        document.processing_error = str(exc)
        db.commit()
        raise


def _analyze(pages: list[dict], dates: list[dict], language: str) -> dict:
    provider = AIProvider()
    if provider.live:
        try:
            live = provider.analyze_document(pages, language)
            if live:
                live["analysis_mode"] = "live"
                if "structured_information" not in live:
                    live["structured_information"] = extract_structured_information(pages, dates)
                return live
        except AIProviderError:
            local = build_local_analysis(pages, dates, language)
            local["summary"] = (
                "Live AI analysis failed, so a clearly labeled local analysis was used. " + local["summary"]
            )
            return local
    return build_local_analysis(pages, dates, language)


def _set_status(db: Session, document: Document, status: str) -> None:
    document.processing_status = status
    document.processing_error = None
    db.commit()


def _replace_pages(db: Session, document: Document, pages: list[dict]) -> None:
    db.query(DocumentPage).filter(DocumentPage.document_id == document.id).delete()
    for page in pages:
        db.add(
            DocumentPage(
                document_id=document.id,
                page_number=page["page_number"],
                extracted_text=page.get("text") or "",
            )
        )
    db.commit()


def _store_chunks(db: Session, document: Document, pages: list[dict]) -> None:
    db.query(DocumentChunk).filter(DocumentChunk.document_id == document.id).delete()
    chunks = chunk_pages(pages)
    embeddings = embed_texts([chunk["chunk_text"] for chunk in chunks]) if chunks else []
    for chunk, embedding in zip(chunks, embeddings):
        db.add(
            DocumentChunk(
                document_id=document.id,
                page_number=chunk["page_number"],
                chunk_index=chunk["chunk_index"],
                chunk_text=chunk["chunk_text"],
                embedding=embedding,
            )
        )
    db.commit()


def _store_analysis(db: Session, document: Document, payload: dict, language: str) -> None:
    analysis = document.analysis or DocumentAnalysis(document_id=document.id)
    analysis.summary = payload.get("summary")
    analysis.detailed_summary = payload.get("detailed_summary")
    analysis.main_purpose = payload.get("main_purpose")
    analysis.important_information = payload.get("important_information")
    analysis.target_audience = payload.get("target_audience")
    analysis.key_announcements = payload.get("key_announcements")
    analysis.structured_information = payload.get("structured_information")
    analysis.missing_information = payload.get("missing_information")
    analysis.analysis_status = "completed"
    analysis.analysis_mode = payload.get("analysis_mode") or document.analysis_mode
    analysis.output_language = language
    db.add(analysis)
    db.commit()


def _store_actions(db: Session, document: Document, actions: list[dict]) -> None:
    db.query(ActionItem).filter(
        ActionItem.document_id == document.id, ActionItem.is_custom.is_(False)
    ).delete()
    for item in actions:
        deadline_value = None
        if item.get("deadline"):
            parsed, ambiguous = parse_date_value(str(item["deadline"]))
            if parsed and not ambiguous:
                deadline_value = parsed
        db.add(
            ActionItem(
                document_id=document.id,
                user_id=document.user_id,
                title=item.get("title") or "Review document",
                description=item.get("description"),
                priority=item.get("priority") or "medium",
                status="pending",
                deadline=deadline_value,
                source_page=item.get("source_page"),
                source_excerpt=item.get("source_excerpt"),
                category=item.get("category"),
                is_custom=False,
            )
        )
    db.commit()


def _store_deadlines(db: Session, document: Document, dates: list[dict]) -> None:
    db.query(Deadline).filter(Deadline.document_id == document.id).delete()
    for item in dates:
        parsed = None
        status = "unconfirmed" if item.get("is_ambiguous") else "upcoming"
        if item.get("parsed") and not item.get("is_ambiguous"):
            parsed = datetime.fromisoformat(item["parsed"])
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            if parsed < datetime.now(timezone.utc):
                status = "passed"
        db.add(
            Deadline(
                document_id=document.id,
                user_id=document.user_id,
                title=item.get("title") or "Date mentioned",
                description=item.get("excerpt"),
                deadline_date=parsed,
                deadline_type=item.get("deadline_type") or "other",
                source_page=item.get("page_number"),
                source_excerpt=item.get("excerpt"),
                status=status,
                is_ambiguous=bool(item.get("is_ambiguous")),
                is_urgent=is_urgent(item.get("parsed")) and not item.get("is_ambiguous"),
            )
        )
    db.commit()


def _store_eligibility(db: Session, document: Document, user: User | None, structured: dict, language: str) -> None:
    if not document.analysis:
        db.refresh(document)
    profile = {}
    if user and user.profile:
        profile = {
            "education_level": user.profile.education_level,
            "academic_year": user.profile.academic_year,
            "field_of_study": user.profile.field_of_study,
            "country": user.profile.country,
            "age": user.profile.age,
            "gpa": user.profile.gpa,
        }
    report = analyze_eligibility(structured, profile, language)
    if document.analysis:
        document.analysis.eligibility_report = report
        db.commit()


def _document_title(document: Document, structured: dict) -> str:
    extracted = (structured.get("document_title") or {}).get("value")
    if extracted:
        return str(extracted)[:255]
    return document.title
