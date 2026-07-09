"""Module 4 token helpers: refresh JWTs and random URL-safe tokens.

Kept separate from Module 1's security.py so that module is untouched.
"""
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from jose import JWTError, jwt

from app.core.config import settings

REFRESH_TOKEN_EXPIRE_MINUTES = 60 * 24 * 14  # 14 days
VERIFY_TOKEN_EXPIRE_HOURS = 48
RESET_TOKEN_EXPIRE_HOURS = 2


def create_refresh_token(subject: str | Any) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=REFRESH_TOKEN_EXPIRE_MINUTES
    )
    payload = {"exp": expire, "sub": str(subject), "type": "refresh"}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_refresh_token(token: str) -> Optional[str]:
    """Return the subject (user id) if the refresh token is valid, else None."""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
    except JWTError:
        return None
    if payload.get("type") != "refresh":
        return None
    return payload.get("sub")


def generate_url_token(nbytes: int = 32) -> str:
    return secrets.token_urlsafe(nbytes)
