"""Database access functions for the WaterIntake model."""
from datetime import date
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.water import WaterIntake
from app.schemas.water import WaterIntakeCreate, WaterIntakeUpdate


def get(db: Session, water_id: int, user_id: int) -> Optional[WaterIntake]:
    stmt = select(WaterIntake).where(
        WaterIntake.id == water_id, WaterIntake.user_id == user_id
    )
    return db.scalar(stmt)


def list_for_user(
    db: Session,
    user_id: int,
    *,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[WaterIntake]:
    stmt = select(WaterIntake).where(WaterIntake.user_id == user_id)

    if date_from:
        stmt = stmt.where(WaterIntake.date >= date_from)
    if date_to:
        stmt = stmt.where(WaterIntake.date <= date_to)

    stmt = stmt.order_by(WaterIntake.date.desc(), WaterIntake.id.desc())
    stmt = stmt.offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def create(db: Session, user_id: int, data: WaterIntakeCreate) -> WaterIntake:
    obj = WaterIntake(user_id=user_id, **data.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update(db: Session, obj: WaterIntake, data: WaterIntakeUpdate) -> WaterIntake:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete(db: Session, obj: WaterIntake) -> None:
    db.delete(obj)
    db.commit()
