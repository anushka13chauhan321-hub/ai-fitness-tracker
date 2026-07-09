"""Composes the upgraded dashboard overview from other services/models."""
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.crud import goal as goal_crud
from app.crud import weight as weight_crud
from app.models.workout import Workout
from app.schemas.overview import DashboardOverview
from app.services import dashboard_service


def _clamp_pct(value: float) -> float:
    return round(max(0.0, min(100.0, value)), 1)


def _workout_count(db: Session, user_id: int, start: date, end: date) -> int:
    return int(
        db.scalar(
            select(func.count(Workout.id)).where(
                Workout.user_id == user_id,
                Workout.workout_date >= start,
                Workout.workout_date <= end,
            )
        )
        or 0
    )


def _earliest_weight(db: Session, user_id: int):
    from app.models.weight import WeightEntry

    return db.scalar(
        select(WeightEntry.weight)
        .where(WeightEntry.user_id == user_id)
        .order_by(WeightEntry.date.asc(), WeightEntry.id.asc())
        .limit(1)
    )


def get_overview(db: Session, user_id: int, day: date) -> DashboardOverview:
    summary = dashboard_service.get_daily_summary(db, user_id, day)
    goal = goal_crud.get_active(db, user_id)
    latest_weight = weight_crud.get_latest(db, user_id)
    current_weight = latest_weight.weight if latest_weight else None

    target_weight = goal.target_weight if goal else None
    remaining_weight = None
    if current_weight is not None and target_weight is not None:
        remaining_weight = round(current_weight - target_weight, 1)

    workouts_today = _workout_count(db, user_id, day, day)
    workouts_week = _workout_count(db, user_id, day - timedelta(days=6), day)
    workouts_month = _workout_count(db, user_id, day - timedelta(days=29), day)

    # Weekly / monthly progress against workout targets.
    weekly_progress = 0.0
    monthly_progress = 0.0
    if goal and goal.target_workouts_per_week:
        weekly_progress = _clamp_pct(
            workouts_week / goal.target_workouts_per_week * 100
        )
        monthly_target = goal.target_workouts_per_week * (30 / 7)
        if monthly_target:
            monthly_progress = _clamp_pct(workouts_month / monthly_target * 100)

    # Composite goal completion.
    components = []
    if goal and target_weight is not None and current_weight is not None:
        start_w = _earliest_weight(db, user_id)
        if start_w is not None and start_w != target_weight:
            if target_weight <= start_w:  # weight-loss goal
                frac = (start_w - current_weight) / (start_w - target_weight)
            else:  # weight-gain goal
                frac = (current_weight - start_w) / (target_weight - start_w)
            components.append(max(0.0, min(1.0, frac)))
    if goal and goal.target_workouts_per_week:
        components.append(
            min(1.0, workouts_week / goal.target_workouts_per_week)
        )
    if goal and goal.target_water:
        components.append(min(1.0, summary.water_ml / goal.target_water))
    goal_completion = _clamp_pct(
        (sum(components) / len(components) * 100) if components else 0.0
    )

    # Daily activity score (0-100).
    workout_score = min(workouts_today, 2) / 2 * 35
    water_score = min(1.0, summary.water_ml / 2000) * 30
    burn_score = min(1.0, summary.calories_burned / 300) * 20
    diet_score = 15 if summary.calories_consumed > 0 else 0
    activity_score = _clamp_pct(
        workout_score + water_score + burn_score + diet_score
    )

    return DashboardOverview(
        date=day,
        current_weight=current_weight,
        target_weight=target_weight,
        remaining_weight=remaining_weight,
        calories_burned_today=summary.calories_burned,
        calories_consumed_today=summary.calories_consumed,
        water_ml_today=summary.water_ml,
        water_glasses_today=summary.water_glasses,
        workout_count_today=workouts_today,
        workout_count_week=workouts_week,
        weekly_progress_percent=weekly_progress,
        monthly_progress_percent=monthly_progress,
        goal_completion_percent=goal_completion,
        daily_activity_score=activity_score,
        has_active_goal=goal is not None,
    )
