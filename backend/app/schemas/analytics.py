"""Schemas for analytics summaries and statistics."""
from datetime import date as date_type
from typing import List, Optional

from pydantic import BaseModel


# ── daily points ────────────────────────────────────────────
class DailyActivityPoint(BaseModel):
    date: date_type
    calories_burned: float
    calories_consumed: float
    water_ml: int
    workouts: int


class WorkoutDailyPoint(BaseModel):
    date: date_type
    workouts: int
    calories: float
    duration: int


class DietDailyPoint(BaseModel):
    date: date_type
    calories: float
    protein: float
    carbohydrates: float
    fats: float


class WaterDailyPoint(BaseModel):
    date: date_type
    ml: int
    glasses: int


class WeightPoint(BaseModel):
    date: date_type
    weight: float
    body_fat_percentage: Optional[float] = None


# ── category breakdowns ─────────────────────────────────────
class CategoryCount(BaseModel):
    label: str
    count: int
    calories: float


# ── period summaries ────────────────────────────────────────
class PeriodSummary(BaseModel):
    period: str
    start_date: date_type
    end_date: date_type
    calories_burned: float
    calories_consumed: float
    net_calories: float
    water_ml: int
    workout_count: int
    active_days: int
    daily: List[DailyActivityPoint]


# ── statistics ──────────────────────────────────────────────
class WorkoutStats(BaseModel):
    range_days: int
    total_workouts: int
    total_calories_burned: float
    total_duration_minutes: int
    avg_calories_per_workout: float
    by_category: List[CategoryCount]
    daily: List[WorkoutDailyPoint]


class DietStats(BaseModel):
    range_days: int
    total_calories: float
    avg_calories_per_day: float
    total_protein: float
    total_carbohydrates: float
    total_fats: float
    by_meal_type: List[CategoryCount]
    daily: List[DietDailyPoint]


class WaterStats(BaseModel):
    range_days: int
    total_ml: int
    total_glasses: int
    avg_ml_per_day: float
    daily: List[WaterDailyPoint]


class WeightProgress(BaseModel):
    start_weight: Optional[float] = None
    latest_weight: Optional[float] = None
    change: Optional[float] = None
    min_weight: Optional[float] = None
    max_weight: Optional[float] = None
    series: List[WeightPoint]
