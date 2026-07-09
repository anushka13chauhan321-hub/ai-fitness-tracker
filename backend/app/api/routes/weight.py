"""Weight tracking CRUD endpoints (JWT-protected)."""
from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.weight import (
    WeightEntryCreate,
    WeightEntryRead,
    WeightEntryUpdate,
)
from app.services import weight_service

router = APIRouter(prefix="/weights", tags=["weights"])


@router.get("", response_model=List[WeightEntryRead])
def list_weights(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return weight_service.list_weights(
        db,
        current_user.id,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )


@router.post("", response_model=WeightEntryRead, status_code=status.HTTP_201_CREATED)
def create_weight(
    payload: WeightEntryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return weight_service.create_weight(db, current_user.id, payload)


@router.get("/{entry_id}", response_model=WeightEntryRead)
def get_weight(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return weight_service.get_weight(db, entry_id, current_user.id)


@router.put("/{entry_id}", response_model=WeightEntryRead)
def update_weight(
    entry_id: int,
    payload: WeightEntryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return weight_service.update_weight(db, entry_id, current_user.id, payload)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_weight(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    weight_service.delete_weight(db, entry_id, current_user.id)
