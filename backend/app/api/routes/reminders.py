"""Reminder + notification settings endpoints (JWT-protected)."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.crud import reminder as crud
from app.db.session import get_db
from app.models.user import User
from app.schemas.reminder import (
    NotificationSettingRead,
    NotificationSettingUpdate,
    ReminderCreate,
    ReminderRead,
    ReminderUpdate,
)

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.get("", response_model=List[ReminderRead])
def list_reminders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return crud.list_reminders(db, current_user.id)


@router.post("", response_model=ReminderRead, status_code=status.HTTP_201_CREATED)
def create_reminder(
    payload: ReminderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return crud.create_reminder(db, current_user.id, payload)


@router.put("/{rid}", response_model=ReminderRead)
def update_reminder(
    rid: int,
    payload: ReminderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    obj = crud.get_reminder(db, rid, current_user.id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Reminder not found")
    return crud.update_reminder(db, obj, payload)


@router.delete("/{rid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reminder(
    rid: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    obj = crud.get_reminder(db, rid, current_user.id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Reminder not found")
    crud.delete_reminder(db, obj)


@router.get("/settings/me", response_model=NotificationSettingRead)
def get_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return crud.get_or_create_settings(db, current_user.id)


@router.put("/settings/me", response_model=NotificationSettingRead)
def update_settings(
    payload: NotificationSettingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    obj = crud.get_or_create_settings(db, current_user.id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj
