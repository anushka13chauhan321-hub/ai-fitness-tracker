"""Audit-log writer."""
from typing import Optional

from sqlalchemy.orm import Session

from app.models.security_models import AuditLog


def log_action(
    db: Session,
    action: str,
    *,
    user_id: Optional[int] = None,
    detail: Optional[str] = None,
    ip_address: Optional[str] = None,
) -> None:
    db.add(
        AuditLog(
            user_id=user_id, action=action, detail=detail, ip_address=ip_address
        )
    )
    db.commit()
