"""Analytics endpoints (JWT-protected)."""
from datetime import date as date_type

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.analytics import (
    DietStats,
    PeriodSummary,
    WaterStats,
    WeightProgress,
    WorkoutStats,
)
from app.services import analytics_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _end_date(end: date_type | None) -> date_type:
    return end or date_type.today()


@router.get("/weekly", response_model=PeriodSummary)
def weekly(
    end: date_type | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return analytics_service.weekly_summary(db, current_user.id, _end_date(end))


@router.get("/monthly", response_model=PeriodSummary)
def monthly(
    end: date_type | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return analytics_service.monthly_summary(db, current_user.id, _end_date(end))


@router.get("/workouts", response_model=WorkoutStats)
def workout_statistics(
    days: int = Query(30, ge=1, le=365),
    end: date_type | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return analytics_service.workout_stats(
        db, current_user.id, _end_date(end), days
    )


@router.get("/diet", response_model=DietStats)
def diet_statistics(
    days: int = Query(30, ge=1, le=365),
    end: date_type | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return analytics_service.diet_stats(db, current_user.id, _end_date(end), days)


@router.get("/water", response_model=WaterStats)
def water_statistics(
    days: int = Query(30, ge=1, le=365),
    end: date_type | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return analytics_service.water_stats(db, current_user.id, _end_date(end), days)


@router.get("/weight-progress", response_model=WeightProgress)
def weight_progress(
    days: int = Query(90, ge=0, le=365, description="0 = all history"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return analytics_service.weight_progress(db, current_user.id, days)
