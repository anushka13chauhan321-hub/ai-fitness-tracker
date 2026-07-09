"""Security-flow schemas: refresh, verification, password reset."""
from pydantic import BaseModel, EmailStr, Field


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AccessToken(BaseModel):
    access_token: str
    token_type: str = "bearer"


class EmailRequest(BaseModel):
    email: EmailStr


class TokenAction(BaseModel):
    """Dev-mode response echoing the issued token (no email server wired up)."""

    message: str
    token: str


class VerifyRequest(BaseModel):
    token: str


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8, max_length=128)
