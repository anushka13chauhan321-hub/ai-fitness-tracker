"""Top-level API router. Add new resource routers here as the app grows."""
from fastapi import APIRouter

from app.api.routes import (
    admin,
    ai,
    analytics,
    auth,
    dashboard,
    dashboard_overview,
    diet,
    goals,
    health,
    profile,
    reminders,
    reports,
    security,
    water,
    weight,
    workouts,
)

api_router = APIRouter()
api_router.include_router(auth.router)

# Module 2 — activity tracking
api_router.include_router(workouts.router)
api_router.include_router(diet.router)
api_router.include_router(water.router)
api_router.include_router(weight.router)
api_router.include_router(dashboard.router)

# Module 3 — goals, health metrics, analytics, upgraded dashboard
api_router.include_router(goals.router)
api_router.include_router(health.router)
api_router.include_router(analytics.router)
api_router.include_router(dashboard_overview.router)

# Module 4 — AI assistant, reports, reminders, profile, admin, security
api_router.include_router(ai.router)
api_router.include_router(reports.router)
api_router.include_router(reminders.router)
api_router.include_router(profile.router)
api_router.include_router(admin.router)
api_router.include_router(security.router)
