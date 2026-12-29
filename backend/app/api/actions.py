from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_owned_document
from app.database.session import get_db
from app.models import ActionItem, User
from app.schemas.action import ActionCreateRequest, ActionResponse, ActionUpdateRequest
from app.schemas.common import MessageResponse
from app.services.activity import log_activity

router = APIRouter(prefix="/api/actions", tags=["actions"])


@router.get("", response_model=list[ActionResponse])
def list_actions(
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = None,
    document_id: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ActionItem]:
    query = db.query(ActionItem).filter(ActionItem.user_id == user.id)
    if status_filter:
        query = query.filter(ActionItem.status == status_filter)
    if priority:
        query = query.filter(ActionItem.priority == priority)
    if document_id:
        query = query.filter(ActionItem.document_id == document_id)
    return query.order_by(ActionItem.created_at.desc()).all()


@router.post("", response_model=ActionResponse, status_code=status.HTTP_201_CREATED)
def create_action(
    payload: ActionCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ActionItem:
    if payload.document_id:
        get_owned_document(payload.document_id, user, db)
    action = ActionItem(
        user_id=user.id,
        document_id=payload.document_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        status=payload.status,
        deadline=payload.deadline,
        source_page=payload.source_page,
        category=payload.category,
        is_custom=True,
    )
    db.add(action)
    log_activity(db, user.id, "action_created", f"Added action: {action.title}", payload.document_id)
    db.commit()
    db.refresh(action)
    return action


@router.patch("/{action_id}", response_model=ActionResponse)
def update_action(
    action_id: str,
    payload: ActionUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ActionItem:
    action = db.get(ActionItem, action_id)
    if not action or action.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(action, field, value)
    log_activity(db, user.id, "action_updated", f"Updated action: {action.title}", action.document_id)
    db.commit()
    db.refresh(action)
    return action


@router.delete("/{action_id}", response_model=MessageResponse)
def delete_action(
    action_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    action = db.get(ActionItem, action_id)
    if not action or action.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action not found")
    db.delete(action)
    log_activity(db, user.id, "action_deleted", f"Deleted action: {action.title}", action.document_id)
    db.commit()
    return MessageResponse(message="Action deleted")
