"""Aggregation logic for the dashboard daily summary."""
from datetime import date as date_type

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.crud import weight as weight_crud
from app.models.diet import Diet
from app.models.water import WaterIntake
from app.models.workout import Workout
from app.schemas.dashboard import DashboardSummary


def get_daily_summary(
    db: Session, user_id: int, day: date_type
) -> DashboardSummary:
    calories_burned = db.scalar(
        select(func.coalesce(func.sum(Workout.calories_burned), 0.0)).where(
            Workout.user_id == user_id, Workout.workout_date == day
        )
    )

    calories_consumed = db.scalar(
        select(func.coalesce(func.sum(Diet.calories), 0.0)).where(
            Diet.user_id == user_id, Diet.date == day
        )
    )

    # Single query for both water aggregates (was two separate round-trips).
    water_glasses, water_ml = db.execute(
        select(
            func.coalesce(func.sum(WaterIntake.glasses), 0),
            func.coalesce(func.sum(WaterIntake.quantity_ml), 0),
        ).where(WaterIntake.user_id == user_id, WaterIntake.date == day)
    ).one()

    latest_weight = weight_crud.get_latest(db, user_id)

    return DashboardSummary(
        date=day,
        calories_burned=float(calories_burned or 0.0),
        calories_consumed=float(calories_consumed or 0.0),
        water_glasses=int(water_glasses or 0),
        water_ml=int(water_ml or 0),
        current_weight=latest_weight.weight if latest_weight else None,
    )
