from sqlalchemy.orm import Session

from app.models import Activity, Notification


def log_activity(db: Session, user_id: str, activity_type: str, message: str, document_id: str | None = None) -> None:
    db.add(
        Activity(
            user_id=user_id,
            activity_type=activity_type,
            message=message,
            document_id=document_id,
        )
    )


def notify(db: Session, user_id: str, title: str, body: str) -> None:
    db.add(Notification(user_id=user_id, title=title, body=body))
