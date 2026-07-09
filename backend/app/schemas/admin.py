"""Admin panel schemas."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr


class AdminUserRow(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    full_name: str
    is_active: bool
    is_admin: bool = False
    is_verified: bool = False
    created_at: datetime


class AdminUserPage(BaseModel):
    items: List[AdminUserRow]
    total: int
    page: int
    size: int
    pages: int


class AdminStats(BaseModel):
    total_users: int
    active_users: int
    inactive_users: int
    admin_users: int
    verified_users: int
    total_workouts: int
    total_diet_entries: int
    total_water_entries: int
    total_weight_entries: int
    total_goals: int


class AuditLogRow(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: Optional[int]
    action: str
    detail: Optional[str]
    ip_address: Optional[str]
    created_at: datetime
