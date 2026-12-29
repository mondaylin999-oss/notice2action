from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user, get_owned_document
from app.database.session import get_db
from app.models import Deadline, User
from app.schemas.action import DeadlineCreateRequest, DeadlineResponse, DeadlineUpdateRequest
from app.services.activity import log_activity

router = APIRouter(prefix="/api/deadlines", tags=["deadlines"])


def _serialize(deadline: Deadline) -> DeadlineResponse:
    countdown = None
    if deadline.deadline_date:
        deadline_date = deadline.deadline_date
        if deadline_date.tzinfo is None:
            deadline_date = deadline_date.replace(tzinfo=timezone.utc)
        delta = deadline_date.date() - datetime.now(timezone.utc).date()
        countdown = delta.days
    return DeadlineResponse(
        id=deadline.id,
        document_id=deadline.document_id,
        title=deadline.title,
        description=deadline.description,
        deadline_date=deadline.deadline_date,
        deadline_type=deadline.deadline_type,
        source_page=deadline.source_page,
        source_excerpt=deadline.source_excerpt,
        status=deadline.status,
        is_ambiguous=deadline.is_ambiguous,
        is_urgent=deadline.is_urgent,
        created_at=deadline.created_at,
        document_title=deadline.document.title if deadline.document else None,
        countdown_days=countdown,
    )


@router.get("", response_model=list[DeadlineResponse])
def list_deadlines(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[DeadlineResponse]:
    items = (
        db.query(Deadline)
        .options(joinedload(Deadline.document))
        .filter(Deadline.user_id == user.id)
        .order_by(Deadline.deadline_date.asc().nulls_last())
        .all()
    )
    return [_serialize(item) for item in items]


@router.post("", response_model=DeadlineResponse, status_code=status.HTTP_201_CREATED)
def create_deadline(
    payload: DeadlineCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DeadlineResponse:
    if payload.document_id:
        get_owned_document(payload.document_id, user, db)
    deadline = Deadline(
        user_id=user.id,
        document_id=payload.document_id,
        title=payload.title,
        description=payload.description,
        deadline_date=payload.deadline_date,
        deadline_type=payload.deadline_type,
        source_page=payload.source_page,
        is_ambiguous=payload.is_ambiguous,
        status="unconfirmed" if payload.is_ambiguous or payload.deadline_date is None else "upcoming",
    )
    db.add(deadline)
    log_activity(db, user.id, "deadline_created", f"Added deadline: {deadline.title}", payload.document_id)
    db.commit()
    db.refresh(deadline)
    return _serialize(deadline)


@router.patch("/{deadline_id}", response_model=DeadlineResponse)
def update_deadline(
    deadline_id: str,
    payload: DeadlineUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DeadlineResponse:
    deadline = db.get(Deadline, deadline_id)
    if not deadline or deadline.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deadline not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(deadline, field, value)
    log_activity(db, user.id, "deadline_updated", f"Updated deadline: {deadline.title}", deadline.document_id)
    db.commit()
    db.refresh(deadline)
    return _serialize(deadline)
