"""Pydantic schemas for the Water Intake resource."""
from datetime import date as date_type
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class WaterIntakeBase(BaseModel):
    glasses: int = Field(0, ge=0)
    quantity_ml: int = Field(0, ge=0)
    date: date_type


class WaterIntakeCreate(WaterIntakeBase):
    pass


class WaterIntakeUpdate(BaseModel):
    glasses: Optional[int] = Field(None, ge=0)
    quantity_ml: Optional[int] = Field(None, ge=0)
    date: Optional[date_type] = None


class WaterIntakeRead(WaterIntakeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
