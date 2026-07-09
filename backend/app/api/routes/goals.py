"""Goal CRUD endpoints (JWT-protected, paginated)."""
import math
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.goal import GoalCreate, GoalRead, GoalStatus, GoalUpdate
from app.schemas.pagination import Page
from app.services import goal_service

router = APIRouter(prefix="/goals", tags=["goals"])


@router.get("", response_model=Page[GoalRead])
def list_goals(
    status_filter: Optional[GoalStatus] = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    skip = (page - 1) * size
    items, total = goal_service.list_goals(
        db,
        current_user.id,
        status_filter=status_filter.value if status_filter else None,
        skip=skip,
        limit=size,
    )
    pages = math.ceil(total / size) if total else 0
    return Page(items=items, total=total, page=page, size=size, pages=pages)


@router.post("", response_model=GoalRead, status_code=status.HTTP_201_CREATED)
def create_goal(
    payload: GoalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return goal_service.create_goal(db, current_user.id, payload)


@router.get("/{goal_id}", response_model=GoalRead)
def get_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return goal_service.get_goal(db, goal_id, current_user.id)


@router.put("/{goal_id}", response_model=GoalRead)
def update_goal(
    goal_id: int,
    payload: GoalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return goal_service.update_goal(db, goal_id, current_user.id, payload)


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    goal_service.delete_goal(db, goal_id, current_user.id)
