"""Rule-based AI fitness assistant.

Recommendations are derived from the user's profile (height/age/gender/activity),
latest weight, workout/diet/water history, active goal, and computed BMI/BMR.
Deterministic and fully testable — no external LLM dependency.
"""
from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from app.crud import goal as goal_crud
from app.crud import weight as weight_crud
from app.schemas.ai import (
    DietRecommendation,
    FullRecommendations,
    Tip,
    TipsResponse,
    WorkoutRecommendation,
)
from app.schemas.health import (
    ActivityLevel,
    Gender,
    HealthMetricsRequest,
)
from app.services import account_service, analytics_service, health_service

EXERCISES = {
    "Cardio": ["Running", "Cycling", "Rowing", "Jump rope", "Brisk walking"],
    "Strength": ["Squats", "Deadlifts", "Bench press", "Rows", "Overhead press"],
    "Flexibility": ["Yoga flow", "Dynamic stretching", "Pilates", "Mobility drills"],
    "Full body": ["Burpees", "Kettlebell swings", "Circuit training", "Lunges"],
}


def _metrics(db: Session, user_id: int):
    account = account_service.get_account(db, user_id)
    latest = weight_crud.get_latest(db, user_id)
    current_weight = latest.weight if latest else None

    bmi = bmi_cat = bmr = tdee = None
    complete = bool(
        account
        and account.height_cm
        and account.age
        and account.gender
        and current_weight
    )
    if complete:
        req = HealthMetricsRequest(
            weight=current_weight,
            height=account.height_cm,
            age=account.age,
            gender=Gender(account.gender),
            activity_level=ActivityLevel(account.activity_level or "moderate"),
        )
        res = health_service.calculate(req)
        bmi, bmi_cat, bmr, tdee = (
            res.bmi,
            res.bmi_category,
            res.bmr,
            res.recommended_calories,
        )
    return {
        "account": account,
        "current_weight": current_weight,
        "bmi": bmi,
        "bmi_category": bmi_cat,
        "bmr": bmr,
        "tdee": tdee,
        "profile_complete": complete,
    }


def _workout_context(db: Session, user_id: int, day: date):
    weekly = analytics_service.weekly_summary(db, user_id, day)
    stats = analytics_service.workout_stats(db, user_id, day, 7)
    cats = {c.label.lower(): c.count for c in stats.by_category}
    return weekly.workout_count, cats


def recommend_workout(db: Session, user_id: int, day: date) -> WorkoutRecommendation:
    m = _metrics(db, user_id)
    week_count, cats = _workout_context(db, user_id, day)

    rest = week_count >= 6
    cardio = cats.get("cardio", 0)
    strength = cats.get("strength", 0)

    if rest:
        focus = "Active recovery"
        exercises = EXERCISES["Flexibility"]
        intensity = "Low"
        duration = 30
        rationale = (
            f"You've trained {week_count} of the last 7 days — a rest or "
            "recovery day will help your body adapt and prevent overtraining."
        )
    else:
        if m["bmi_category"] in ("Overweight", "Obese"):
            focus = "Cardio"
            intensity = "Moderate"
        elif cardio <= strength:
            focus = "Cardio"
            intensity = "Moderate"
        else:
            focus = "Strength"
            intensity = "Moderate to high"
        exercises = EXERCISES[focus]
        duration = 45 if focus == "Cardio" else 40
        rationale = (
            f"Over the last 7 days you logged {week_count} workout(s) "
            f"({cardio} cardio, {strength} strength). Focusing on {focus.lower()} "
            "keeps your training balanced"
        )
        if m["bmi_category"]:
            rationale += f" and suits your BMI category ({m['bmi_category']})."
        else:
            rationale += "."

    return WorkoutRecommendation(
        focus=focus,
        intensity=intensity,
        duration_minutes=duration,
        suggested_exercises=exercises,
        rest_day_recommended=rest,
        rationale=rationale,
    )


def recommend_diet(db: Session, user_id: int, day: date) -> DietRecommendation:
    m = _metrics(db, user_id)
    goal = goal_crud.get_active(db, user_id)

    if m["tdee"]:
        calories = int(m["tdee"])
        note = f"Based on your BMR ({int(m['bmr'])} kcal) and activity level"
        if goal and goal.target_weight and m["current_weight"]:
            if goal.target_weight < m["current_weight"]:
                calories = max(int(m["bmr"]), calories - 500)
                note += ", adjusted for a ~0.5 kg/week weight-loss goal."
            elif goal.target_weight > m["current_weight"]:
                calories += 300
                note += ", adjusted for a lean weight-gain goal."
            else:
                note += " to maintain your current weight."
        else:
            note += "."
    else:
        calories = goal.target_calories if goal and goal.target_calories else 2000
        calories = int(calories)
        note = (
            "Estimated from a general baseline — complete your profile "
            "(height, age, gender) for a personalized BMR-based target."
        )

    protein = int(calories * 0.30 / 4)
    carbs = int(calories * 0.40 / 4)
    fats = int(calories * 0.30 / 9)

    if m["current_weight"]:
        water = int(round(m["current_weight"] * 35))
    elif goal and goal.target_water:
        water = int(goal.target_water)
    else:
        water = 2500

    meals = [
        "Breakfast: oats with berries and Greek yogurt",
        "Lunch: grilled chicken, quinoa, mixed vegetables",
        "Snack: apple with a handful of almonds",
        "Dinner: baked salmon, brown rice, steamed greens",
    ]
    return DietRecommendation(
        recommended_calories=calories,
        protein_g=protein,
        carbohydrates_g=carbs,
        fats_g=fats,
        water_ml=water,
        sample_meals=meals,
        rationale=note,
    )


def _daily_tips(db: Session, user_id: int, day: date) -> list[Tip]:
    from app.services import dashboard_service

    summary = dashboard_service.get_daily_summary(db, user_id, day)
    tips: list[Tip] = []
    if summary.water_ml < 1500:
        tips.append(
            Tip(
                category="hydration",
                message=f"You've logged {summary.water_ml} ml of water today — "
                "aim for at least 2 L.",
            )
        )
    else:
        tips.append(
            Tip(category="hydration", message="Great hydration today — keep it up!")
        )
    if summary.calories_burned == 0:
        tips.append(
            Tip(
                category="activity",
                message="No workout logged yet today. Even a 20-minute walk counts.",
            )
        )
    if summary.calories_consumed == 0:
        tips.append(
            Tip(
                category="nutrition",
                message="Remember to log your meals to track your intake accurately.",
            )
        )
    return tips


def _weekly_tips(db: Session, user_id: int, day: date) -> list[Tip]:
    weekly = analytics_service.weekly_summary(db, user_id, day)
    progress = analytics_service.weight_progress(db, user_id, 30)
    tips: list[Tip] = []
    tips.append(
        Tip(
            category="consistency",
            message=f"You were active on {weekly.active_days} of the last 7 days.",
        )
    )
    if progress.change is not None and progress.change != 0:
        direction = "down" if progress.change < 0 else "up"
        tips.append(
            Tip(
                category="weight",
                message=f"Your weight is {direction} {abs(progress.change)} kg "
                "over the last month.",
            )
        )
    if weekly.workout_count < 3:
        tips.append(
            Tip(
                category="training",
                message="Try to reach at least 3 workouts per week for steady gains.",
            )
        )
    return tips


def get_tips(db: Session, user_id: int, day: date) -> TipsResponse:
    return TipsResponse(
        daily_tips=_daily_tips(db, user_id, day),
        weekly_tips=_weekly_tips(db, user_id, day),
    )


def _goal_suggestions(db: Session, user_id: int, day: date) -> list[str]:
    goal = goal_crud.get_active(db, user_id)
    if goal is None:
        return ["Set an active goal to unlock tailored achievement suggestions."]
    suggestions: list[str] = []
    weekly = analytics_service.weekly_summary(db, user_id, day)
    if goal.target_workouts_per_week:
        remaining = goal.target_workouts_per_week - weekly.workout_count
        if remaining > 0:
            suggestions.append(
                f"{remaining} more workout(s) this week to hit your weekly target."
            )
        else:
            suggestions.append("You've met your weekly workout target — well done!")
    latest = weight_crud.get_latest(db, user_id)
    if goal.target_weight and latest:
        diff = round(latest.weight - goal.target_weight, 1)
        if abs(diff) < 0.1:
            suggestions.append("You've reached your target weight!")
        else:
            verb = "lose" if diff > 0 else "gain"
            suggestions.append(f"{abs(diff)} kg to {verb} to reach your target weight.")
    if goal.target_water:
        suggestions.append(
            f"Keep hydration near your {goal.target_water} ml daily target."
        )
    return suggestions


def full_recommendations(
    db: Session, user_id: int, day: Optional[date] = None
) -> FullRecommendations:
    day = day or date.today()
    m = _metrics(db, user_id)
    workout = recommend_workout(db, user_id, day)
    diet = recommend_diet(db, user_id, day)
    tips = get_tips(db, user_id, day)
    return FullRecommendations(
        bmi=m["bmi"],
        bmi_category=m["bmi_category"],
        bmr=m["bmr"],
        workout=workout,
        diet=diet,
        tips=tips,
        goal_suggestions=_goal_suggestions(db, user_id, day),
        calorie_recommendation=diet.recommended_calories,
        water_recommendation_ml=diet.water_ml,
        rest_day_recommended=workout.rest_day_recommended,
        profile_complete=m["profile_complete"],
    )
