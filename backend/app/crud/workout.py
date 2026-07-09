"""Database access functions for the Workout model."""
from datetime import date
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.workout import Workout
from app.schemas.workout import WorkoutCreate, WorkoutUpdate


def get(db: Session, workout_id: int, user_id: int) -> Optional[Workout]:
    stmt = select(Workout).where(
        Workout.id == workout_id, Workout.user_id == user_id
    )
    return db.scalar(stmt)


def list_for_user(
    db: Session,
    user_id: int,
    *,
    search: Optional[str] = None,
    category: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[Workout]:
    stmt = select(Workout).where(Workout.user_id == user_id)

    if search:
        stmt = stmt.where(Workout.exercise_name.ilike(f"%{search}%"))
    if category:
        stmt = stmt.where(Workout.category == category)
    if date_from:
        stmt = stmt.where(Workout.workout_date >= date_from)
    if date_to:
        stmt = stmt.where(Workout.workout_date <= date_to)

    stmt = stmt.order_by(Workout.workout_date.desc(), Workout.id.desc())
    stmt = stmt.offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def create(db: Session, user_id: int, data: WorkoutCreate) -> Workout:
    obj = Workout(user_id=user_id, **data.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update(db: Session, obj: Workout, data: WorkoutUpdate) -> Workout:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete(db: Session, obj: Workout) -> None:
    db.delete(obj)
    db.commit()
