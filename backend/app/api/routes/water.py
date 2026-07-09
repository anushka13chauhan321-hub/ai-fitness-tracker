"""Water intake CRUD endpoints (JWT-protected)."""
from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.water import (
    WaterIntakeCreate,
    WaterIntakeRead,
    WaterIntakeUpdate,
)
from app.services import water_service

router = APIRouter(prefix="/water", tags=["water"])


@router.get("", response_model=List[WaterIntakeRead])
def list_water(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return water_service.list_water(
        db,
        current_user.id,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )


@router.post("", response_model=WaterIntakeRead, status_code=status.HTTP_201_CREATED)
def create_water(
    payload: WaterIntakeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return water_service.create_water(db, current_user.id, payload)


@router.get("/{water_id}", response_model=WaterIntakeRead)
def get_water(
    water_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return water_service.get_water(db, water_id, current_user.id)


@router.put("/{water_id}", response_model=WaterIntakeRead)
def update_water(
    water_id: int,
    payload: WaterIntakeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return water_service.update_water(db, water_id, current_user.id, payload)


@router.delete("/{water_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_water(
    water_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    water_service.delete_water(db, water_id, current_user.id)
