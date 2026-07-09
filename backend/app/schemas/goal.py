"""Pydantic schemas for the Goal resource."""
from datetime import date as date_type
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class GoalStatus(str, Enum):
    active = "active"
    completed = "completed"
    abandoned = "abandoned"


class GoalBase(BaseModel):
    target_weight: Optional[float] = Field(None, gt=0)
    target_calories: Optional[float] = Field(None, ge=0)
    target_water: Optional[int] = Field(None, ge=0)
    target_workouts_per_week: Optional[int] = Field(None, ge=0, le=21)
    target_steps: Optional[int] = Field(None, ge=0)
    deadline: Optional[date_type] = None
    status: GoalStatus = GoalStatus.active

    @model_validator(mode="after")
    def at_least_one_target(self):
        targets = [
            self.target_weight,
            self.target_calories,
            self.target_water,
            self.target_workouts_per_week,
            self.target_steps,
        ]
        if all(t is None for t in targets):
            raise ValueError("At least one target must be provided.")
        return self


class GoalCreate(GoalBase):
    pass


class GoalUpdate(BaseModel):
    target_weight: Optional[float] = Field(None, gt=0)
    target_calories: Optional[float] = Field(None, ge=0)
    target_water: Optional[int] = Field(None, ge=0)
    target_workouts_per_week: Optional[int] = Field(None, ge=0, le=21)
    target_steps: Optional[int] = Field(None, ge=0)
    deadline: Optional[date_type] = None
    status: Optional[GoalStatus] = None


class GoalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    target_weight: Optional[float]
    target_calories: Optional[float]
    target_water: Optional[int]
    target_workouts_per_week: Optional[int]
    target_steps: Optional[int]
    deadline: Optional[date_type]
    status: str
