"""Business logic for water intake. Handles ownership and not-found errors."""
from datetime import date
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.crud import water as crud
from app.models.water import WaterIntake
from app.schemas.water import WaterIntakeCreate, WaterIntakeUpdate


def _get_or_404(db: Session, water_id: int, user_id: int) -> WaterIntake:
    obj = crud.get(db, water_id, user_id)
    if obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Water entry not found"
        )
    return obj


def list_water(
    db: Session,
    user_id: int,
    *,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[WaterIntake]:
    return crud.list_for_user(
        db,
        user_id,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )


def get_water(db: Session, water_id: int, user_id: int) -> WaterIntake:
    return _get_or_404(db, water_id, user_id)


def create_water(db: Session, user_id: int, data: WaterIntakeCreate) -> WaterIntake:
    return crud.create(db, user_id, data)


def update_water(
    db: Session, water_id: int, user_id: int, data: WaterIntakeUpdate
) -> WaterIntake:
    obj = _get_or_404(db, water_id, user_id)
    return crud.update(db, obj, data)


def delete_water(db: Session, water_id: int, user_id: int) -> None:
    obj = _get_or_404(db, water_id, user_id)
    crud.delete(db, obj)
