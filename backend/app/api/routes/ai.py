"""AI fitness assistant endpoints (JWT-protected)."""
from datetime import date as date_type

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.ai import (
    DietRecommendation,
    FullRecommendations,
    TipsResponse,
    WorkoutRecommendation,
)
from app.services import ai_service

router = APIRouter(prefix="/ai", tags=["ai"])


def _day(day: date_type | None) -> date_type:
    return day or date_type.today()


@router.get("/workout", response_model=WorkoutRecommendation)
def ai_workout(
    day: date_type | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return ai_service.recommend_workout(db, current_user.id, _day(day))


@router.get("/diet", response_model=DietRecommendation)
def ai_diet(
    day: date_type | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return ai_service.recommend_diet(db, current_user.id, _day(day))


@router.get("/tips", response_model=TipsResponse)
def ai_tips(
    day: date_type | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return ai_service.get_tips(db, current_user.id, _day(day))


@router.get("/recommendations", response_model=FullRecommendations)
def ai_recommendations(
    day: date_type | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return ai_service.full_recommendations(db, current_user.id, _day(day))
