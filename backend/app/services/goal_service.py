"""Business logic for goals."""
from typing import List, Optional, Tuple

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.crud import goal as crud
from app.models.goal import Goal
from app.schemas.goal import GoalCreate, GoalUpdate


def _get_or_404(db: Session, goal_id: int, user_id: int) -> Goal:
    obj = crud.get(db, goal_id, user_id)
    if obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Goal not found"
        )
    return obj


def list_goals(
    db: Session,
    user_id: int,
    *,
    status_filter: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> Tuple[List[Goal], int]:
    return crud.list_paginated(
        db, user_id, status=status_filter, skip=skip, limit=limit
    )


def get_goal(db: Session, goal_id: int, user_id: int) -> Goal:
    return _get_or_404(db, goal_id, user_id)


def create_goal(db: Session, user_id: int, data: GoalCreate) -> Goal:
    return crud.create(db, user_id, data)


def update_goal(
    db: Session, goal_id: int, user_id: int, data: GoalUpdate
) -> Goal:
    obj = _get_or_404(db, goal_id, user_id)
    return crud.update(db, obj, data)


def delete_goal(db: Session, goal_id: int, user_id: int) -> None:
    obj = _get_or_404(db, goal_id, user_id)
    crud.delete(db, obj)
