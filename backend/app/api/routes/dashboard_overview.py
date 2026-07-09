"""Upgraded dashboard overview endpoint (JWT-protected).

Kept in a separate module from Module 2's dashboard.py so that file is untouched.
"""
from datetime import date as date_type

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.overview import DashboardOverview
from app.services import overview_service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/overview", response_model=DashboardOverview)
def dashboard_overview(
    day: date_type | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return overview_service.get_overview(
        db, current_user.id, day or date_type.today()
    )
