"""Schema for the upgraded dashboard overview."""
from datetime import date as date_type
from typing import Optional

from pydantic import BaseModel


class DashboardOverview(BaseModel):
    date: date_type

    # Weight
    current_weight: Optional[float] = None
    target_weight: Optional[float] = None
    remaining_weight: Optional[float] = None

    # Today's activity
    calories_burned_today: float
    calories_consumed_today: float
    water_ml_today: int
    water_glasses_today: int
    workout_count_today: int
    workout_count_week: int

    # Progress
    weekly_progress_percent: float
    monthly_progress_percent: float
    goal_completion_percent: float
    daily_activity_score: float

    has_active_goal: bool
