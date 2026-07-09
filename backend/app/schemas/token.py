"""Schemas related to JWT tokens."""
from typing import Optional

from pydantic import BaseModel

from app.schemas.user import UserRead


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenWithUser(Token):
    """Returned on login/register so the frontend gets the user in one call."""

    user: UserRead


class TokenPayload(BaseModel):
    sub: Optional[str] = None
