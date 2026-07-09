"""Schema for the dashboard daily-summary response."""
from datetime import date as date_type
from typing import Optional

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    date: date_type
    calories_burned: float
    calories_consumed: float
    water_glasses: int
    water_ml: int
    current_weight: Optional[float] = None
