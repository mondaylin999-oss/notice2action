from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class DocumentResponse(ORMModel):
    id: str
    title: str
    original_filename: str
    file_type: str
    file_size: int
    category: str
    processing_status: str
    processing_error: str | None = None
    page_count: int
    analysis_mode: str
    uploaded_at: datetime
    action_count: int = 0


class DocumentDetailResponse(DocumentResponse):
    pages: list[dict[str, Any]] = []


class AnalysisResponse(ORMModel):
    id: str
    document_id: str
    summary: str | None = None
    detailed_summary: str | None = None
    main_purpose: str | None = None
    important_information: list[Any] | None = None
    target_audience: str | None = None
    key_announcements: list[Any] | None = None
    structured_information: dict[str, Any] | None = None
    missing_information: list[Any] | None = None
    eligibility_report: dict[str, Any] | None = None
    analysis_status: str
    analysis_mode: str
    output_language: str
    created_at: datetime


class AnalyzeRequest(BaseModel):
    output_language: str | None = Field(default=None, pattern="^(en|my)$")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    output_language: str | None = Field(default=None, pattern="^(en|my)$")


class ChatMessageResponse(ORMModel):
    id: str
    role: str
    content: str
    citations: list[Any] | None = None
    analysis_mode: str
    created_at: datetime


class EligibilityRequest(BaseModel):
    output_language: str | None = Field(default=None, pattern="^(en|my)$")
