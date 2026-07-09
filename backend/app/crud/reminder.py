"""CRUD for reminders and notification settings."""
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.reminder import NotificationSetting, Reminder
from app.schemas.reminder import ReminderCreate, ReminderUpdate


def list_reminders(db: Session, user_id: int) -> List[Reminder]:
    stmt = (
        select(Reminder)
        .where(Reminder.user_id == user_id)
        .order_by(Reminder.time.asc())
    )
    return list(db.scalars(stmt).all())


def get_reminder(db: Session, rid: int, user_id: int) -> Optional[Reminder]:
    return db.scalar(
        select(Reminder).where(Reminder.id == rid, Reminder.user_id == user_id)
    )


def create_reminder(db: Session, user_id: int, data: ReminderCreate) -> Reminder:
    payload = data.model_dump()
    payload["type"] = payload["type"].value
    obj = Reminder(user_id=user_id, **payload)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_reminder(db: Session, obj: Reminder, data: ReminderUpdate) -> Reminder:
    changes = data.model_dump(exclude_unset=True)
    if "type" in changes and changes["type"] is not None:
        changes["type"] = changes["type"].value
    for k, v in changes.items():
        setattr(obj, k, v)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete_reminder(db: Session, obj: Reminder) -> None:
    db.delete(obj)
    db.commit()


def get_or_create_settings(db: Session, user_id: int) -> NotificationSetting:
    obj = db.scalar(
        select(NotificationSetting).where(
            NotificationSetting.user_id == user_id
        )
    )
    if obj is None:
        obj = NotificationSetting(user_id=user_id)
        db.add(obj)
        db.commit()
        db.refresh(obj)
    return obj
