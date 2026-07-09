"""Pydantic schemas for the Weight Tracking resource."""
from datetime import date as date_type
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class WeightEntryBase(BaseModel):
    weight: float = Field(..., gt=0)
    body_fat_percentage: Optional[float] = Field(None, ge=0, le=100)
    date: date_type


class WeightEntryCreate(WeightEntryBase):
    pass


class WeightEntryUpdate(BaseModel):
    weight: Optional[float] = Field(None, gt=0)
    body_fat_percentage: Optional[float] = Field(None, ge=0, le=100)
    date: Optional[date_type] = None


class WeightEntryRead(WeightEntryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
