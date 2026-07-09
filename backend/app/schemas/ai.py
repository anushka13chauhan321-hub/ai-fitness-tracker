"""AI assistant response schemas."""
from typing import List, Optional

from pydantic import BaseModel


class WorkoutRecommendation(BaseModel):
    focus: str
    intensity: str
    duration_minutes: int
    suggested_exercises: List[str]
    rest_day_recommended: bool
    rationale: str


class DietRecommendation(BaseModel):
    recommended_calories: int
    protein_g: int
    carbohydrates_g: int
    fats_g: int
    water_ml: int
    sample_meals: List[str]
    rationale: str


class Tip(BaseModel):
    category: str
    message: str


class TipsResponse(BaseModel):
    daily_tips: List[Tip]
    weekly_tips: List[Tip]


class FullRecommendations(BaseModel):
    bmi: Optional[float] = None
    bmi_category: Optional[str] = None
    bmr: Optional[float] = None
    workout: WorkoutRecommendation
    diet: DietRecommendation
    tips: TipsResponse
    goal_suggestions: List[str]
    calorie_recommendation: int
    water_recommendation_ml: int
    rest_day_recommended: bool
    profile_complete: bool
