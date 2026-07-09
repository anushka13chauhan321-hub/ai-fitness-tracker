"""Analytics: period summaries, per-resource statistics, weight progress.

All series are zero-filled across the requested date range so charts render a
continuous timeline.
"""
from datetime import date, timedelta
from typing import Dict, List

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.diet import Diet
from app.models.water import WaterIntake
from app.models.weight import WeightEntry
from app.models.workout import Workout
from app.schemas.analytics import (
    CategoryCount,
    DailyActivityPoint,
    DietDailyPoint,
    DietStats,
    PeriodSummary,
    WaterDailyPoint,
    WaterStats,
    WeightPoint,
    WeightProgress,
    WorkoutDailyPoint,
    WorkoutStats,
)


def _date_range(start: date, end: date) -> List[date]:
    days = (end - start).days
    return [start + timedelta(days=i) for i in range(days + 1)]


# ── period summary (weekly / monthly) ───────────────────────
def period_summary(
    db: Session, user_id: int, start: date, end: date, label: str
) -> PeriodSummary:
    burned_rows = db.execute(
        select(
            Workout.workout_date,
            func.coalesce(func.sum(Workout.calories_burned), 0.0),
            func.count(Workout.id),
        )
        .where(
            Workout.user_id == user_id,
            Workout.workout_date >= start,
            Workout.workout_date <= end,
        )
        .group_by(Workout.workout_date)
    ).all()
    burned_map = {r[0]: (float(r[1]), int(r[2])) for r in burned_rows}

    consumed_rows = db.execute(
        select(Diet.date, func.coalesce(func.sum(Diet.calories), 0.0))
        .where(Diet.user_id == user_id, Diet.date >= start, Diet.date <= end)
        .group_by(Diet.date)
    ).all()
    consumed_map = {r[0]: float(r[1]) for r in consumed_rows}

    water_rows = db.execute(
        select(WaterIntake.date, func.coalesce(func.sum(WaterIntake.quantity_ml), 0))
        .where(
            WaterIntake.user_id == user_id,
            WaterIntake.date >= start,
            WaterIntake.date <= end,
        )
        .group_by(WaterIntake.date)
    ).all()
    water_map = {r[0]: int(r[1]) for r in water_rows}

    daily: List[DailyActivityPoint] = []
    total_burned = total_consumed = 0.0
    total_water = 0
    total_workouts = 0
    active_days = 0
    for d in _date_range(start, end):
        burned, wcount = burned_map.get(d, (0.0, 0))
        consumed = consumed_map.get(d, 0.0)
        water = water_map.get(d, 0)
        daily.append(
            DailyActivityPoint(
                date=d,
                calories_burned=burned,
                calories_consumed=consumed,
                water_ml=water,
                workouts=wcount,
            )
        )
        total_burned += burned
        total_consumed += consumed
        total_water += water
        total_workouts += wcount
        if burned or consumed or water or wcount:
            active_days += 1

    return PeriodSummary(
        period=label,
        start_date=start,
        end_date=end,
        calories_burned=total_burned,
        calories_consumed=total_consumed,
        net_calories=total_consumed - total_burned,
        water_ml=total_water,
        workout_count=total_workouts,
        active_days=active_days,
        daily=daily,
    )


def weekly_summary(db: Session, user_id: int, end: date) -> PeriodSummary:
    return period_summary(db, user_id, end - timedelta(days=6), end, "weekly")


def monthly_summary(db: Session, user_id: int, end: date) -> PeriodSummary:
    return period_summary(db, user_id, end - timedelta(days=29), end, "monthly")


# ── workout statistics ──────────────────────────────────────
def workout_stats(db: Session, user_id: int, end: date, days: int) -> WorkoutStats:
    start = end - timedelta(days=days - 1)
    rows = db.execute(
        select(
            Workout.workout_date,
            func.count(Workout.id),
            func.coalesce(func.sum(Workout.calories_burned), 0.0),
            func.coalesce(func.sum(Workout.duration_minutes), 0),
        )
        .where(
            Workout.user_id == user_id,
            Workout.workout_date >= start,
            Workout.workout_date <= end,
        )
        .group_by(Workout.workout_date)
    ).all()
    day_map = {r[0]: (int(r[1]), float(r[2]), int(r[3])) for r in rows}

    daily = [
        WorkoutDailyPoint(
            date=d,
            workouts=day_map.get(d, (0, 0.0, 0))[0],
            calories=day_map.get(d, (0, 0.0, 0))[1],
            duration=day_map.get(d, (0, 0.0, 0))[2],
        )
        for d in _date_range(start, end)
    ]

    cat_rows = db.execute(
        select(
            Workout.category,
            func.count(Workout.id),
            func.coalesce(func.sum(Workout.calories_burned), 0.0),
        )
        .where(
            Workout.user_id == user_id,
            Workout.workout_date >= start,
            Workout.workout_date <= end,
        )
        .group_by(Workout.category)
    ).all()
    by_category = [
        CategoryCount(label=r[0], count=int(r[1]), calories=float(r[2]))
        for r in cat_rows
    ]

    total_workouts = sum(p.workouts for p in daily)
    total_cal = sum(p.calories for p in daily)
    total_dur = sum(p.duration for p in daily)
    avg = total_cal / total_workouts if total_workouts else 0.0

    return WorkoutStats(
        range_days=days,
        total_workouts=total_workouts,
        total_calories_burned=total_cal,
        total_duration_minutes=total_dur,
        avg_calories_per_workout=round(avg, 1),
        by_category=by_category,
        daily=daily,
    )


# ── diet statistics ─────────────────────────────────────────
def diet_stats(db: Session, user_id: int, end: date, days: int) -> DietStats:
    start = end - timedelta(days=days - 1)
    rows = db.execute(
        select(
            Diet.date,
            func.coalesce(func.sum(Diet.calories), 0.0),
            func.coalesce(func.sum(Diet.protein), 0.0),
            func.coalesce(func.sum(Diet.carbohydrates), 0.0),
            func.coalesce(func.sum(Diet.fats), 0.0),
        )
        .where(Diet.user_id == user_id, Diet.date >= start, Diet.date <= end)
        .group_by(Diet.date)
    ).all()
    day_map = {
        r[0]: (float(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in rows
    }

    daily = [
        DietDailyPoint(
            date=d,
            calories=day_map.get(d, (0.0, 0.0, 0.0, 0.0))[0],
            protein=day_map.get(d, (0.0, 0.0, 0.0, 0.0))[1],
            carbohydrates=day_map.get(d, (0.0, 0.0, 0.0, 0.0))[2],
            fats=day_map.get(d, (0.0, 0.0, 0.0, 0.0))[3],
        )
        for d in _date_range(start, end)
    ]

    meal_rows = db.execute(
        select(
            Diet.meal_type,
            func.count(Diet.id),
            func.coalesce(func.sum(Diet.calories), 0.0),
        )
        .where(Diet.user_id == user_id, Diet.date >= start, Diet.date <= end)
        .group_by(Diet.meal_type)
    ).all()
    by_meal_type = [
        CategoryCount(label=r[0], count=int(r[1]), calories=float(r[2]))
        for r in meal_rows
    ]

    total_cal = sum(p.calories for p in daily)
    return DietStats(
        range_days=days,
        total_calories=total_cal,
        avg_calories_per_day=round(total_cal / days, 1) if days else 0.0,
        total_protein=sum(p.protein for p in daily),
        total_carbohydrates=sum(p.carbohydrates for p in daily),
        total_fats=sum(p.fats for p in daily),
        by_meal_type=by_meal_type,
        daily=daily,
    )


# ── water statistics ────────────────────────────────────────
def water_stats(db: Session, user_id: int, end: date, days: int) -> WaterStats:
    start = end - timedelta(days=days - 1)
    rows = db.execute(
        select(
            WaterIntake.date,
            func.coalesce(func.sum(WaterIntake.quantity_ml), 0),
            func.coalesce(func.sum(WaterIntake.glasses), 0),
        )
        .where(
            WaterIntake.user_id == user_id,
            WaterIntake.date >= start,
            WaterIntake.date <= end,
        )
        .group_by(WaterIntake.date)
    ).all()
    day_map = {r[0]: (int(r[1]), int(r[2])) for r in rows}

    daily = [
        WaterDailyPoint(
            date=d,
            ml=day_map.get(d, (0, 0))[0],
            glasses=day_map.get(d, (0, 0))[1],
        )
        for d in _date_range(start, end)
    ]
    total_ml = sum(p.ml for p in daily)
    return WaterStats(
        range_days=days,
        total_ml=total_ml,
        total_glasses=sum(p.glasses for p in daily),
        avg_ml_per_day=round(total_ml / days, 1) if days else 0.0,
        daily=daily,
    )


# ── weight progress ─────────────────────────────────────────
def weight_progress(db: Session, user_id: int, days: int) -> WeightProgress:
    stmt = select(WeightEntry).where(WeightEntry.user_id == user_id)
    if days > 0:
        start = date.today() - timedelta(days=days - 1)
        stmt = stmt.where(WeightEntry.date >= start)
    stmt = stmt.order_by(WeightEntry.date.asc(), WeightEntry.id.asc())
    entries = list(db.scalars(stmt).all())

    series = [
        WeightPoint(
            date=e.date,
            weight=e.weight,
            body_fat_percentage=e.body_fat_percentage,
        )
        for e in entries
    ]
    if not entries:
        return WeightProgress(series=[])

    weights = [e.weight for e in entries]
    return WeightProgress(
        start_weight=weights[0],
        latest_weight=weights[-1],
        change=round(weights[-1] - weights[0], 1),
        min_weight=min(weights),
        max_weight=max(weights),
        series=series,
    )
