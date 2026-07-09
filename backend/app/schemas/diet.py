"""Pydantic schemas for the Diet resource."""
from datetime import date as date_type
from datetime import time as time_type
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DietBase(BaseModel):
    meal_type: str = Field(..., min_length=1, max_length=50)
    food_name: str = Field(..., min_length=1, max_length=255)
    calories: float = Field(0.0, ge=0)
    protein: float = Field(0.0, ge=0)
    carbohydrates: float = Field(0.0, ge=0)
    fats: float = Field(0.0, ge=0)
    meal_time: Optional[time_type] = None
    date: date_type


class DietCreate(DietBase):
    pass


class DietUpdate(BaseModel):
    meal_type: Optional[str] = Field(None, min_length=1, max_length=50)
    food_name: Optional[str] = Field(None, min_length=1, max_length=255)
    calories: Optional[float] = Field(None, ge=0)
    protein: Optional[float] = Field(None, ge=0)
    carbohydrates: Optional[float] = Field(None, ge=0)
    fats: Optional[float] = Field(None, ge=0)
    meal_time: Optional[time_type] = None
    date: Optional[date_type] = None


class DietRead(DietBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
