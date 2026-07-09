"""Diet CRUD endpoints (JWT-protected)."""
from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.diet import DietCreate, DietRead, DietUpdate
from app.services import diet_service

router = APIRouter(prefix="/diets", tags=["diets"])


@router.get("", response_model=List[DietRead])
def list_diets(
    search: Optional[str] = Query(None, description="Search by food name"),
    meal_type: Optional[str] = Query(None, description="Filter by meal type"),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return diet_service.list_diets(
        db,
        current_user.id,
        search=search,
        meal_type=meal_type,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )


@router.post("", response_model=DietRead, status_code=status.HTTP_201_CREATED)
def create_diet(
    payload: DietCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return diet_service.create_diet(db, current_user.id, payload)


@router.get("/{diet_id}", response_model=DietRead)
def get_diet(
    diet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return diet_service.get_diet(db, diet_id, current_user.id)


@router.put("/{diet_id}", response_model=DietRead)
def update_diet(
    diet_id: int,
    payload: DietUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return diet_service.update_diet(db, diet_id, current_user.id, payload)


@router.delete("/{diet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_diet(
    diet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    diet_service.delete_diet(db, diet_id, current_user.id)
