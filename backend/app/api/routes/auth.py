"""Authentication endpoints: register, login, and current-user lookup."""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.config import settings
from app.core.rate_limit import RateLimiter
from app.core.security import create_access_token
from app.crud import user as user_crud
from app.db.session import get_db
from app.models.user import User
from app.schemas.token import TokenWithUser
from app.schemas.user import UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])

# Throttle credential endpoints to blunt brute-force / signup abuse. Skipped in
# dev/test (settings.DEBUG) so the test suite can register many users quickly.
_login_limiter = RateLimiter(max_requests=10, window_seconds=60)
_register_limiter = RateLimiter(max_requests=10, window_seconds=60)


@router.post(
    "/register",
    response_model=TokenWithUser,
    status_code=status.HTTP_201_CREATED,
)
def register(
    user_in: UserCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    """Create a new account and return an access token."""
    if not settings.DEBUG:
        _register_limiter.check(request)
    existing = user_crud.get_user_by_email(db, user_in.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists.",
        )
    user = user_crud.create_user(db, user_in)
    access_token = create_access_token(subject=user.id)
    return TokenWithUser(access_token=access_token, user=user)


@router.post("/login", response_model=TokenWithUser)
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """OAuth2-compatible login.

    Note: the OAuth2 form uses a `username` field — we treat it as the email.
    """
    if not settings.DEBUG:
        _login_limiter.check(request)
    user = user_crud.authenticate_user(
        db, email=form_data.username, password=form_data.password
    )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(subject=user.id)
    return TokenWithUser(access_token=access_token, user=user)


@router.get("/me", response_model=UserRead)
def read_current_user(current_user: User = Depends(get_current_active_user)):
    """Return the currently authenticated user."""
    return current_user
