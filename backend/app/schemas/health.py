"""Schemas for BMI / BMR / recommendation calculations."""
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Gender(str, Enum):
    male = "male"
    female = "female"


class ActivityLevel(str, Enum):
    sedentary = "sedentary"
    light = "light"
    moderate = "moderate"
    active = "active"
    very_active = "very_active"


class HealthMetricsRequest(BaseModel):
    weight: float = Field(..., gt=0, description="Weight in kilograms")
    height: float = Field(..., gt=0, description="Height in centimeters")
    age: int = Field(..., gt=0, le=120)
    gender: Gender = Gender.male
    activity_level: ActivityLevel = ActivityLevel.moderate


class HealthMetricsResponse(BaseModel):
    bmi: float
    bmi_category: str
    body_status: str
    bmr: float
    recommended_calories: float
    recommended_water_ml: int
    healthy_weight_min: float
    healthy_weight_max: float
