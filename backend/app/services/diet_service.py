"""Business logic for diet entries. Handles ownership and not-found errors."""
from datetime import date
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.crud import diet as crud
from app.models.diet import Diet
from app.schemas.diet import DietCreate, DietUpdate


def _get_or_404(db: Session, diet_id: int, user_id: int) -> Diet:
    obj = crud.get(db, diet_id, user_id)
    if obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Diet entry not found"
        )
    return obj


def list_diets(
    db: Session,
    user_id: int,
    *,
    search: Optional[str] = None,
    meal_type: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[Diet]:
    return crud.list_for_user(
        db,
        user_id,
        search=search,
        meal_type=meal_type,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )


def get_diet(db: Session, diet_id: int, user_id: int) -> Diet:
    return _get_or_404(db, diet_id, user_id)


def create_diet(db: Session, user_id: int, data: DietCreate) -> Diet:
    return crud.create(db, user_id, data)


def update_diet(db: Session, diet_id: int, user_id: int, data: DietUpdate) -> Diet:
    obj = _get_or_404(db, diet_id, user_id)
    return crud.update(db, obj, data)


def delete_diet(db: Session, diet_id: int, user_id: int) -> None:
    obj = _get_or_404(db, diet_id, user_id)
    crud.delete(db, obj)
