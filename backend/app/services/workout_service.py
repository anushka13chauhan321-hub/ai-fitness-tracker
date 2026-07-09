"""Business logic for workouts. Handles ownership and not-found errors."""
from datetime import date
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.crud import workout as crud
from app.models.workout import Workout
from app.schemas.workout import WorkoutCreate, WorkoutUpdate


def _get_or_404(db: Session, workout_id: int, user_id: int) -> Workout:
    obj = crud.get(db, workout_id, user_id)
    if obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found"
        )
    return obj


def list_workouts(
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
    return crud.list_for_user(
        db,
        user_id,
        search=search,
        category=category,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )


def get_workout(db: Session, workout_id: int, user_id: int) -> Workout:
    return _get_or_404(db, workout_id, user_id)


def create_workout(db: Session, user_id: int, data: WorkoutCreate) -> Workout:
    return crud.create(db, user_id, data)


def update_workout(
    db: Session, workout_id: int, user_id: int, data: WorkoutUpdate
) -> Workout:
    obj = _get_or_404(db, workout_id, user_id)
    return crud.update(db, obj, data)


def delete_workout(db: Session, workout_id: int, user_id: int) -> None:
    obj = _get_or_404(db, workout_id, user_id)
    crud.delete(db, obj)
