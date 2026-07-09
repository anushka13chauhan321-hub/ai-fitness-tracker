"""Pure calculation logic for BMI, BMR, and recommendations.

BMR uses the Mifflin-St Jeor equation. Recommended calories apply an activity
multiplier (TDEE). Recommended water is derived from body weight.
"""
from app.schemas.health import (
    ActivityLevel,
    HealthMetricsRequest,
    HealthMetricsResponse,
)

ACTIVITY_MULTIPLIERS = {
    ActivityLevel.sedentary: 1.2,
    ActivityLevel.light: 1.375,
    ActivityLevel.moderate: 1.55,
    ActivityLevel.active: 1.725,
    ActivityLevel.very_active: 1.9,
}


def _bmi_category(bmi: float) -> str:
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal weight"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def _body_status(bmi: float) -> str:
    if bmi < 18.5:
        return "Below healthy range — consider gaining weight."
    if bmi < 25:
        return "Healthy range — keep it up!"
    if bmi < 30:
        return "Above healthy range — consider a calorie deficit."
    return "Well above healthy range — consult a professional."


def calculate(req: HealthMetricsRequest) -> HealthMetricsResponse:
    height_m = req.height / 100.0
    bmi = req.weight / (height_m * height_m)

    # Mifflin-St Jeor
    base = 10 * req.weight + 6.25 * req.height - 5 * req.age
    bmr = base + 5 if req.gender.value == "male" else base - 161

    multiplier = ACTIVITY_MULTIPLIERS[req.activity_level]
    recommended_calories = bmr * multiplier

    # ~35 ml per kg of body weight
    recommended_water_ml = int(round(req.weight * 35))

    healthy_min = 18.5 * height_m * height_m
    healthy_max = 24.9 * height_m * height_m

    return HealthMetricsResponse(
        bmi=round(bmi, 1),
        bmi_category=_bmi_category(bmi),
        body_status=_body_status(bmi),
        bmr=round(bmr, 0),
        recommended_calories=round(recommended_calories, 0),
        recommended_water_ml=recommended_water_ml,
        healthy_weight_min=round(healthy_min, 1),
        healthy_weight_max=round(healthy_max, 1),
    )
