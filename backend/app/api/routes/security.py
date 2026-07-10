"""Extended auth/security flows (Module 4).

Shares the /auth prefix with Module 1's auth router but adds only new paths,
so the original auth.py is untouched. No email server is wired up, so the
verification and reset endpoints return the token in the response (dev mode).
"""
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.config import settings
from app.core.auth_tokens import (
    RESET_TOKEN_EXPIRE_HOURS,
    VERIFY_TOKEN_EXPIRE_HOURS,
    create_refresh_token,
    decode_refresh_token,
    generate_url_token,
)
from app.core.rate_limit import RateLimiter
from app.core.security import create_access_token, hash_password
from app.crud import user as user_crud
from app.db.session import get_db
from app.models.security_models import AuthToken
from app.models.user import User
from app.schemas.security import (
    AccessToken,
    EmailRequest,
    RefreshRequest,
    ResetPasswordRequest,
    TokenAction,
    TokenPair,
    VerifyRequest,
)
from app.services import account_service, audit_service

router = APIRouter(prefix="/auth", tags=["security"])

_forgot_limiter = RateLimiter(max_requests=5, window_seconds=60)
_refresh_limiter = RateLimiter(max_requests=30, window_seconds=60)


def _issue_token(db: Session, user_id: int, purpose: str, hours: int) -> str:
    token = generate_url_token()
    db.add(
        AuthToken(
            user_id=user_id,
            token=token,
            purpose=purpose,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=hours),
        )
    )
    db.commit()
    return token


def _consume_token(db: Session, token: str, purpose: str) -> AuthToken:
    row = db.scalar(
        select(AuthToken).where(
            AuthToken.token == token, AuthToken.purpose == purpose
        )
    )
    if row is None or row.used:
        raise HTTPException(status_code=400, detail="Invalid or used token.")
    expires = row.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Token has expired.")
    return row


@router.post("/refresh-token", response_model=TokenPair)
def issue_refresh_token(
    current_user: User = Depends(get_current_active_user),
):
    """Exchange a valid access token for an access+refresh pair."""
    return TokenPair(
        access_token=create_access_token(subject=current_user.id),
        refresh_token=create_refresh_token(subject=current_user.id),
    )


@router.post("/refresh", response_model=AccessToken)
def refresh_access_token(
    payload: RefreshRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    if not settings.DEBUG:
        _refresh_limiter.check(request)
    sub = decode_refresh_token(payload.refresh_token)
    if sub is None:
        raise HTTPException(status_code=401, detail="Invalid refresh token.")
    user = user_crud.get_user_by_id(db, int(sub))
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid refresh token.")
    return AccessToken(access_token=create_access_token(subject=user.id))


@router.post("/request-verification", response_model=TokenAction)
def request_verification(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    token = _issue_token(db, current_user.id, "verify", VERIFY_TOKEN_EXPIRE_HOURS)
    return TokenAction(message="Verification token issued.", token=token)


@router.post("/verify-email")
def verify_email(
    payload: VerifyRequest,
    db: Session = Depends(get_db),
):
    row = _consume_token(db, payload.token, "verify")
    row.used = True
    account = account_service.get_or_create_account(db, row.user_id)
    account.is_verified = True
    db.add_all([row, account])
    db.commit()
    audit_service.log_action(db, "email_verified", user_id=row.user_id)
    return {"message": "Email verified."}


@router.post("/forgot-password", response_model=TokenAction)
def forgot_password(
    payload: EmailRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    if not settings.DEBUG:
        _forgot_limiter.check(request)
    user = user_crud.get_user_by_email(db, payload.email)
    if user is None:
        # Return 200 with no token so the response can't be used to enumerate
        # which emails are registered.
        return TokenAction(
            message="If that email is registered, a reset token has been sent.",
            token="",
        )
    token = _issue_token(db, user.id, "reset", RESET_TOKEN_EXPIRE_HOURS)
    audit_service.log_action(
        db,
        "password_reset_requested",
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
    )
    return TokenAction(
        message="If that email is registered, a reset token has been sent.",
        # Only expose the token in dev/test. In production it must be delivered
        # out-of-band (email); echoing it here would let anyone who knows an
        # email address reset that account's password and take it over.
        token=token if settings.DEBUG else "",
    )


@router.post("/reset-password")
def reset_password(
    payload: ResetPasswordRequest,
    db: Session = Depends(get_db),
):
    row = _consume_token(db, payload.token, "reset")
    user = user_crud.get_user_by_id(db, row.user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found.")
    user.hashed_password = hash_password(payload.new_password)
    row.used = True
    db.add_all([user, row])
    db.commit()
    audit_service.log_action(db, "password_reset", user_id=user.id)
    return {"message": "Password has been reset."}
