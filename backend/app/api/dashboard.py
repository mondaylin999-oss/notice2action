from datetime import datetime, timezone


def _aware(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models import ActionItem, Activity, Deadline, Document, Notification, User

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
def dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    documents = (
        db.query(Document)
        .options(joinedload(Document.actions))
        .filter(Document.user_id == user.id)
        .order_by(Document.uploaded_at.desc())
        .all()
    )
    actions = db.query(ActionItem).filter(ActionItem.user_id == user.id).all()
    deadlines = (
        db.query(Deadline)
        .options(joinedload(Deadline.document))
        .filter(Deadline.user_id == user.id)
        .all()
    )
    upcoming = [
        item
        for item in deadlines
        if _aware(item.deadline_date) and _aware(item.deadline_date) >= datetime.now(timezone.utc) and not item.is_ambiguous
    ]
    upcoming.sort(key=lambda item: _aware(item.deadline_date) or datetime.max.replace(tzinfo=timezone.utc))
    activities = (
        db.query(Activity)
        .filter(Activity.user_id == user.id)
        .order_by(Activity.created_at.desc())
        .limit(12)
        .all()
    )
    return {
        "totals": {
            "documents": len(documents),
            "analyzed": sum(1 for item in documents if item.processing_status == "completed"),
            "pending_actions": sum(1 for item in actions if item.status != "completed"),
            "completed_actions": sum(1 for item in actions if item.status == "completed"),
            "upcoming_deadlines": len(upcoming),
        },
        "recent_documents": [
            {
                "id": item.id,
                "title": item.title,
                "category": item.category,
                "uploaded_at": item.uploaded_at,
                "processing_status": item.processing_status,
                "action_count": len(item.actions or []),
                "analysis_mode": item.analysis_mode,
            }
            for item in documents[:6]
        ],
        "upcoming_deadlines": [
            {
                "id": item.id,
                "title": item.title,
                "deadline_date": item.deadline_date,
                "document_title": item.document.title if item.document else None,
                "is_urgent": item.is_urgent,
                "source_page": item.source_page,
            }
            for item in upcoming[:6]
        ],
        "action_progress": {
            "completed": sum(1 for item in actions if item.status == "completed"),
            "pending": sum(1 for item in actions if item.status != "completed"),
        },
        "activity": [
            {
                "id": item.id,
                "activity_type": item.activity_type,
                "message": item.message,
                "created_at": item.created_at,
            }
            for item in activities
        ],
    }


notifications_router = APIRouter(prefix="/api/notifications", tags=["notifications"])


@notifications_router.get("")
def list_notifications(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[dict]:
    items = (
        db.query(Notification)
        .filter(Notification.user_id == user.id)
        .order_by(Notification.created_at.desc())
        .limit(30)
        .all()
    )
    return [
        {
            "id": item.id,
            "title": item.title,
            "body": item.body,
            "is_read": item.is_read,
            "created_at": item.created_at,
        }
        for item in items
    ]


@notifications_router.post("/{notification_id}/read")
def mark_read(
    notification_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    item = db.get(Notification, notification_id)
    if not item or item.user_id != user.id:
        from fastapi import HTTPException, status

        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    item.is_read = True
    db.commit()
    return {"id": item.id, "is_read": True}
