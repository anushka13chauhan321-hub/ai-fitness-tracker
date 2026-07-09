"""Workout CRUD endpoints (JWT-protected)."""
from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.workout import WorkoutCreate, WorkoutRead, WorkoutUpdate
from app.services import workout_service

router = APIRouter(prefix="/workouts", tags=["workouts"])


@router.get("", response_model=List[WorkoutRead])
def list_workouts(
    search: Optional[str] = Query(None, description="Search by exercise name"),
    category: Optional[str] = Query(None, description="Filter by category"),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return workout_service.list_workouts(
        db,
        current_user.id,
        search=search,
        category=category,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )


@router.post("", response_model=WorkoutRead, status_code=status.HTTP_201_CREATED)
def create_workout(
    payload: WorkoutCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return workout_service.create_workout(db, current_user.id, payload)


@router.get("/{workout_id}", response_model=WorkoutRead)
def get_workout(
    workout_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return workout_service.get_workout(db, workout_id, current_user.id)


@router.put("/{workout_id}", response_model=WorkoutRead)
def update_workout(
    workout_id: int,
    payload: WorkoutUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return workout_service.update_workout(
        db, workout_id, current_user.id, payload
    )


@router.delete("/{workout_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workout(
    workout_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    workout_service.delete_workout(db, workout_id, current_user.id)
