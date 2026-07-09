"""Reminder + notification-setting schemas."""
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ReminderType(str, Enum):
    workout = "workout"
    water = "water"
    meal = "meal"
    weight = "weight"
    goal = "goal"


class ReminderBase(BaseModel):
    type: ReminderType
    time: str = Field(..., pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    frequency: str = Field("daily", pattern="^(daily|weekly)$")
    message: Optional[str] = Field(None, max_length=255)
    enabled: bool = True


class ReminderCreate(ReminderBase):
    pass


class ReminderUpdate(BaseModel):
    type: Optional[ReminderType] = None
    time: Optional[str] = Field(None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    frequency: Optional[str] = Field(None, pattern="^(daily|weekly)$")
    message: Optional[str] = Field(None, max_length=255)
    enabled: Optional[bool] = None


class ReminderRead(ReminderBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int


class NotificationSettingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    workout_enabled: bool
    water_enabled: bool
    meal_enabled: bool
    weight_enabled: bool
    goal_enabled: bool
    email_enabled: bool


class NotificationSettingUpdate(BaseModel):
    workout_enabled: Optional[bool] = None
    water_enabled: Optional[bool] = None
    meal_enabled: Optional[bool] = None
    weight_enabled: Optional[bool] = None
    goal_enabled: Optional[bool] = None
    email_enabled: Optional[bool] = None
