"""Admin panel endpoints. All except /claim require admin privileges."""
import math
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import delete as sa_delete, func, or_, select
from sqlalchemy.orm import Session

from app.api.admin_deps import get_current_admin
from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.account import UserAccount
from app.models.diet import Diet
from app.models.goal import Goal
from app.models.security_models import AuditLog
from app.models.user import User
from app.models.water import WaterIntake
from app.models.weight import WeightEntry
from app.models.workout import Workout
from app.schemas.admin import (
    AdminStats,
    AdminUserPage,
    AdminUserRow,
    AuditLogRow,
)
from app.services import account_service, audit_service

router = APIRouter(prefix="/admin", tags=["admin"])


def _row(user: User, account: Optional[UserAccount]) -> AdminUserRow:
    return AdminUserRow(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        is_admin=account.is_admin if account else False,
        is_verified=account.is_verified if account else False,
        created_at=user.created_at,
    )


@router.post("/claim")
def claim_admin(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Bootstrap: the first user to call this becomes admin if none exists yet."""
    existing_admin = db.scalar(
        select(func.count()).select_from(UserAccount).where(UserAccount.is_admin.is_(True))
    )
    if existing_admin:
        raise HTTPException(status_code=403, detail="An admin already exists.")
    account = account_service.get_or_create_account(db, current_user.id)
    account.is_admin = True
    db.add(account)
    db.commit()
    audit_service.log_action(
        db,
        "admin_claim",
        user_id=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {"message": "You are now an admin."}


@router.get("/users", response_model=AdminUserPage)
def list_users(
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    base = select(User)
    count_q = select(func.count()).select_from(User)
    if search:
        like = f"%{search}%"
        cond = or_(User.email.ilike(like), User.full_name.ilike(like))
        base = base.where(cond)
        count_q = count_q.where(cond)
    total = db.scalar(count_q) or 0
    users = list(
        db.scalars(
            base.order_by(User.id.asc()).offset((page - 1) * size).limit(size)
        ).all()
    )
    accounts = {
        a.user_id: a
        for a in db.scalars(
            select(UserAccount).where(
                UserAccount.user_id.in_([u.id for u in users] or [0])
            )
        ).all()
    }
    items = [_row(u, accounts.get(u.id)) for u in users]
    return AdminUserPage(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=math.ceil(total / size) if total else 0,
    )


@router.get("/stats", response_model=AdminStats)
def stats(
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    def count(model, *where):
        q = select(func.count()).select_from(model)
        for w in where:
            q = q.where(w)
        return db.scalar(q) or 0

    return AdminStats(
        total_users=count(User),
        active_users=count(User, User.is_active.is_(True)),
        inactive_users=count(User, User.is_active.is_(False)),
        admin_users=count(UserAccount, UserAccount.is_admin.is_(True)),
        verified_users=count(UserAccount, UserAccount.is_verified.is_(True)),
        total_workouts=count(Workout),
        total_diet_entries=count(Diet),
        total_water_entries=count(WaterIntake),
        total_weight_entries=count(WeightEntry),
        total_goals=count(Goal),
    )


@router.patch("/users/{user_id}/deactivate", response_model=AdminUserRow)
def deactivate_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    db.add(user)
    db.commit()
    audit_service.log_action(
        db, "user_deactivate", user_id=admin.id, detail=f"target={user_id}"
    )
    return _row(user, account_service.get_account(db, user.id))


@router.patch("/users/{user_id}/activate", response_model=AdminUserRow)
def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = True
    db.add(user)
    db.commit()
    audit_service.log_action(
        db, "user_activate", user_id=admin.id, detail=f"target={user_id}"
    )
    return _row(user, account_service.get_account(db, user.id))


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Admins cannot delete themselves.")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    # Core DELETE so DB-level ON DELETE CASCADE removes dependents (workouts,
    # goals, account rows, etc.) instead of the ORM nulling their FKs.
    db.expunge_all()
    db.execute(sa_delete(User).where(User.id == user_id))
    db.commit()
    audit_service.log_action(
        db, "user_delete", user_id=admin.id, detail=f"target={user_id}"
    )


@router.get("/audit-logs", response_model=List[AuditLogRow])
def audit_logs(
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    rows = db.scalars(
        select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
    ).all()
    return list(rows)
