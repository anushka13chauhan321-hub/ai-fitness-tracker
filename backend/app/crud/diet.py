"""Database access functions for the Diet model."""
from datetime import date
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.diet import Diet
from app.schemas.diet import DietCreate, DietUpdate


def get(db: Session, diet_id: int, user_id: int) -> Optional[Diet]:
    stmt = select(Diet).where(Diet.id == diet_id, Diet.user_id == user_id)
    return db.scalar(stmt)


def list_for_user(
    db: Session,
    user_id: int,
    *,
    search: Optional[str] = None,
    meal_type: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[Diet]:
    stmt = select(Diet).where(Diet.user_id == user_id)

    if search:
        stmt = stmt.where(Diet.food_name.ilike(f"%{search}%"))
    if meal_type:
        stmt = stmt.where(Diet.meal_type == meal_type)
    if date_from:
        stmt = stmt.where(Diet.date >= date_from)
    if date_to:
        stmt = stmt.where(Diet.date <= date_to)

    stmt = stmt.order_by(Diet.date.desc(), Diet.id.desc())
    stmt = stmt.offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def create(db: Session, user_id: int, data: DietCreate) -> Diet:
    obj = Diet(user_id=user_id, **data.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update(db: Session, obj: Diet, data: DietUpdate) -> Diet:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete(db: Session, obj: Diet) -> None:
    db.delete(obj)
    db.commit()
