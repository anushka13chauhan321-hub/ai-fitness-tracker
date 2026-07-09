"""Database access functions for the WeightEntry model."""
from datetime import date
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.weight import WeightEntry
from app.schemas.weight import WeightEntryCreate, WeightEntryUpdate


def get(db: Session, entry_id: int, user_id: int) -> Optional[WeightEntry]:
    stmt = select(WeightEntry).where(
        WeightEntry.id == entry_id, WeightEntry.user_id == user_id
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
) -> List[WeightEntry]:
    stmt = select(WeightEntry).where(WeightEntry.user_id == user_id)

    if date_from:
        stmt = stmt.where(WeightEntry.date >= date_from)
    if date_to:
        stmt = stmt.where(WeightEntry.date <= date_to)

    stmt = stmt.order_by(WeightEntry.date.desc(), WeightEntry.id.desc())
    stmt = stmt.offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def get_latest(db: Session, user_id: int) -> Optional[WeightEntry]:
    stmt = (
        select(WeightEntry)
        .where(WeightEntry.user_id == user_id)
        .order_by(WeightEntry.date.desc(), WeightEntry.id.desc())
        .limit(1)
    )
    return db.scalar(stmt)


def create(db: Session, user_id: int, data: WeightEntryCreate) -> WeightEntry:
    obj = WeightEntry(user_id=user_id, **data.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update(db: Session, obj: WeightEntry, data: WeightEntryUpdate) -> WeightEntry:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete(db: Session, obj: WeightEntry) -> None:
    db.delete(obj)
    db.commit()
