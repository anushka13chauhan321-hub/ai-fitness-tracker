"""Pydantic schemas for the Workout resource."""
from datetime import date as date_type
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class WorkoutBase(BaseModel):
    exercise_name: str = Field(..., min_length=1, max_length=255)
    category: str = Field(..., min_length=1, max_length=100)
    sets: int = Field(0, ge=0)
    reps: int = Field(0, ge=0)
    weight: float = Field(0.0, ge=0)
    duration_minutes: int = Field(0, ge=0)
    calories_burned: float = Field(0.0, ge=0)
    notes: Optional[str] = None
    workout_date: date_type


class WorkoutCreate(WorkoutBase):
    pass


class WorkoutUpdate(BaseModel):
    """All fields optional for partial updates."""

    exercise_name: Optional[str] = Field(None, min_length=1, max_length=255)
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    sets: Optional[int] = Field(None, ge=0)
    reps: Optional[int] = Field(None, ge=0)
    weight: Optional[float] = Field(None, ge=0)
    duration_minutes: Optional[int] = Field(None, ge=0)
    calories_burned: Optional[float] = Field(None, ge=0)
    notes: Optional[str] = None
    workout_date: Optional[date_type] = None


class WorkoutRead(WorkoutBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
