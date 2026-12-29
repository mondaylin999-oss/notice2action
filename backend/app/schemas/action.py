from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class ActionCreateRequest(BaseModel):
    document_id: str | None = None
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    priority: str = Field(default="medium", pattern="^(critical|high|medium|low)$")
    status: str = Field(default="pending", pattern="^(pending|in_progress|completed)$")
    deadline: datetime | None = None
    source_page: int | None = None
    category: str | None = None


class ActionUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    priority: str | None = Field(default=None, pattern="^(critical|high|medium|low)$")
    status: str | None = Field(default=None, pattern="^(pending|in_progress|completed)$")
    deadline: datetime | None = None
    category: str | None = None


class ActionResponse(ORMModel):
    id: str
    document_id: str | None
    title: str
    description: str | None
    priority: str
    status: str
    deadline: datetime | None
    source_page: int | None
    source_excerpt: str | None
    category: str | None
    is_custom: bool
    created_at: datetime


class DeadlineCreateRequest(BaseModel):
    document_id: str | None = None
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    deadline_date: datetime | None = None
    deadline_type: str = "other"
    source_page: int | None = None
    is_ambiguous: bool = False


class DeadlineUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    deadline_date: datetime | None = None
    deadline_type: str | None = None
    status: str | None = None
    is_ambiguous: bool | None = None


class DeadlineResponse(ORMModel):
    id: str
    document_id: str | None
    title: str
    description: str | None
    deadline_date: datetime | None
    deadline_type: str
    source_page: int | None
    source_excerpt: str | None
    status: str
    is_ambiguous: bool
    is_urgent: bool
    created_at: datetime
    document_title: str | None = None
    countdown_days: int | None = None
