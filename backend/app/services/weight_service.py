"""Business logic for weight entries. Handles ownership and not-found errors."""
from datetime import date
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.crud import weight as crud
from app.models.weight import WeightEntry
from app.schemas.weight import WeightEntryCreate, WeightEntryUpdate


def _get_or_404(db: Session, entry_id: int, user_id: int) -> WeightEntry:
    obj = crud.get(db, entry_id, user_id)
    if obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Weight entry not found"
        )
    return obj


def list_weights(
    db: Session,
    user_id: int,
    *,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[WeightEntry]:
    return crud.list_for_user(
        db,
        user_id,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )


def get_weight(db: Session, entry_id: int, user_id: int) -> WeightEntry:
    return _get_or_404(db, entry_id, user_id)


def create_weight(db: Session, user_id: int, data: WeightEntryCreate) -> WeightEntry:
    return crud.create(db, user_id, data)


def update_weight(
    db: Session, entry_id: int, user_id: int, data: WeightEntryUpdate
) -> WeightEntry:
    obj = _get_or_404(db, entry_id, user_id)
    return crud.update(db, obj, data)


def delete_weight(db: Session, entry_id: int, user_id: int) -> None:
    obj = _get_or_404(db, entry_id, user_id)
    crud.delete(db, obj)
