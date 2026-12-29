import json
from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from app.models import Document


def export_json(document: Document) -> bytes:
    payload = {
        "document": {
            "id": document.id,
            "title": document.title,
            "original_filename": document.original_filename,
            "category": document.category,
            "processing_status": document.processing_status,
            "analysis_mode": document.analysis_mode,
            "uploaded_at": document.uploaded_at.isoformat() if document.uploaded_at else None,
        },
        "analysis": None,
        "actions": [],
        "deadlines": [],
    }
    if document.analysis:
        payload["analysis"] = {
            "summary": document.analysis.summary,
            "detailed_summary": document.analysis.detailed_summary,
            "structured_information": document.analysis.structured_information,
            "eligibility_report": document.analysis.eligibility_report,
            "missing_information": document.analysis.missing_information,
            "analysis_mode": document.analysis.analysis_mode,
        }
    payload["actions"] = [
        {
            "title": item.title,
            "description": item.description,
            "priority": item.priority,
            "status": item.status,
            "source_page": item.source_page,
        }
        for item in document.actions
    ]
    payload["deadlines"] = [
        {
            "title": item.title,
            "deadline_date": item.deadline_date.isoformat() if item.deadline_date else None,
            "deadline_type": item.deadline_type,
            "source_page": item.source_page,
            "is_ambiguous": item.is_ambiguous,
        }
        for item in document.deadlines
    ]
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")


def export_pdf(document: Document) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, title=f"NOTICE2ACTION - {document.title}")
    styles = getSampleStyleSheet()
    story = [
        Paragraph("NOTICE2ACTION Analysis Report", styles["Title"]),
        Paragraph("Turn complicated documents into clear actions.", styles["Italic"]),
        Spacer(1, 12),
        Paragraph(f"<b>Document:</b> { _escape(document.title) }", styles["Normal"]),
        Paragraph(f"<b>Original file:</b> { _escape(document.original_filename) }", styles["Normal"]),
        Paragraph(f"<b>Category:</b> { _escape(document.category) }", styles["Normal"]),
        Paragraph(f"<b>Analysis mode:</b> { _escape(document.analysis_mode) }", styles["Normal"]),
        Spacer(1, 12),
    ]
    analysis = document.analysis
    if analysis:
        story.append(Paragraph("Summary", styles["Heading2"]))
        story.append(Paragraph(_escape(analysis.summary or "Not specified"), styles["Normal"]))
        story.append(Spacer(1, 8))
        story.append(Paragraph("Detailed summary", styles["Heading2"]))
        story.append(Paragraph(_escape(analysis.detailed_summary or "Not specified"), styles["Normal"]))
        story.append(Spacer(1, 8))
        story.append(Paragraph("Extracted information", styles["Heading2"]))
        structured = analysis.structured_information or {}
        for key, field in structured.items():
            if key == "raw_text_preview" or not isinstance(field, dict):
                continue
            value = field.get("value") if field.get("value") not in (None, "", []) else "Not specified"
            page = field.get("source_page")
            story.append(
                Paragraph(
                    f"<b>{_escape(key.replace('_', ' ').title())}:</b> {_escape(str(value))} "
                    f"(page {page if page else 'n/a'})",
                    styles["Normal"],
                )
            )
        if analysis.eligibility_report:
            story.append(Spacer(1, 8))
            story.append(Paragraph("Eligibility analysis", styles["Heading2"]))
            story.append(Paragraph(_escape(str(analysis.eligibility_report.get("result"))), styles["Normal"]))
            story.append(Paragraph(_escape(str(analysis.eligibility_report.get("explanation"))), styles["Normal"]))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Action checklist", styles["Heading2"]))
    if document.actions:
        for item in document.actions:
            story.append(
                Paragraph(
                    f"- [{_escape(item.priority)}] {_escape(item.title)} ({_escape(item.status)})",
                    styles["Normal"],
                )
            )
    else:
        story.append(Paragraph("No actions extracted.", styles["Normal"]))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Deadlines", styles["Heading2"]))
    if document.deadlines:
        for item in document.deadlines:
            date_label = item.deadline_date.date().isoformat() if item.deadline_date else "Unconfirmed"
            story.append(
                Paragraph(
                    f"- {_escape(item.title)}: {date_label} (page {item.source_page or 'n/a'})",
                    styles["Normal"],
                )
            )
    else:
        story.append(Paragraph("No deadlines extracted.", styles["Normal"]))
    story.append(Spacer(1, 12))
    story.append(
        Paragraph(
            "Source references are taken from the uploaded document. Missing facts are reported as not specified.",
            styles["Italic"],
        )
    )
    doc.build(story)
    return buffer.getvalue()


def _escape(value: str) -> str:
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
