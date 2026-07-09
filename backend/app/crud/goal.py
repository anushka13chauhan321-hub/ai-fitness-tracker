"""Database access functions for the Goal model."""
from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.goal import Goal
from app.schemas.goal import GoalCreate, GoalUpdate


def get(db: Session, goal_id: int, user_id: int) -> Optional[Goal]:
    stmt = select(Goal).where(Goal.id == goal_id, Goal.user_id == user_id)
    return db.scalar(stmt)


def get_active(db: Session, user_id: int) -> Optional[Goal]:
    stmt = (
        select(Goal)
        .where(Goal.user_id == user_id, Goal.status == "active")
        .order_by(Goal.created_at.desc())
        .limit(1)
    )
    return db.scalar(stmt)


def list_paginated(
    db: Session,
    user_id: int,
    *,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> Tuple[List[Goal], int]:
    base = select(Goal).where(Goal.user_id == user_id)
    count_q = select(func.count()).select_from(Goal).where(Goal.user_id == user_id)
    if status:
        base = base.where(Goal.status == status)
        count_q = count_q.where(Goal.status == status)

    total = db.scalar(count_q) or 0
    base = base.order_by(Goal.created_at.desc()).offset(skip).limit(limit)
    items = list(db.scalars(base).all())
    return items, total


def create(db: Session, user_id: int, data: GoalCreate) -> Goal:
    payload = data.model_dump()
    payload["status"] = payload["status"].value if hasattr(
        payload["status"], "value"
    ) else payload["status"]
    obj = Goal(user_id=user_id, **payload)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update(db: Session, obj: Goal, data: GoalUpdate) -> Goal:
    changes = data.model_dump(exclude_unset=True)
    if "status" in changes and hasattr(changes["status"], "value"):
        changes["status"] = changes["status"].value
    for field, value in changes.items():
        setattr(obj, field, value)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete(db: Session, obj: Goal) -> None:
    db.delete(obj)
    db.commit()
