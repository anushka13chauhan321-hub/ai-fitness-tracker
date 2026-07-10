"""Profile management endpoints (JWT-protected)."""
import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from sqlalchemy import delete as sa_delete
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.security import hash_password, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.profile import PasswordChange, ProfileRead, ProfileUpdate
from app.services import account_service, audit_service

router = APIRouter(prefix="/profile", tags=["profile"])

UPLOAD_DIR = os.path.join("uploads", "avatars")
ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/webp"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


def _to_read(user: User, account) -> ProfileRead:
    return ProfileRead(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        is_admin=account.is_admin if account else False,
        is_verified=account.is_verified if account else False,
        profile_picture=account.profile_picture if account else None,
        bio=account.bio if account else None,
        height_cm=account.height_cm if account else None,
        age=account.age if account else None,
        gender=account.gender if account else None,
        activity_level=account.activity_level if account else None,
    )


@router.get("", response_model=ProfileRead)
def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    account = account_service.get_or_create_account(db, current_user.id)
    return _to_read(current_user, account)


@router.put("", response_model=ProfileRead)
def update_profile(
    payload: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    account = account_service.get_or_create_account(db, current_user.id)
    changes = payload.model_dump(exclude_unset=True)
    if "full_name" in changes:
        current_user.full_name = changes.pop("full_name")
        db.add(current_user)
    for k, v in changes.items():
        setattr(account, k, v)
    db.add(account)
    db.commit()
    db.refresh(account)
    db.refresh(current_user)
    return _to_read(current_user, account)


@router.post("/change-password")
def change_password(
    payload: PasswordChange,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect.")
    current_user.hashed_password = hash_password(payload.new_password)
    db.add(current_user)
    db.commit()
    audit_service.log_action(
        db,
        "password_change",
        user_id=current_user.id,
        ip_address=request.client.host if request.client else None,
    )
    return {"message": "Password updated successfully."}


@router.post("/picture", response_model=ProfileRead)
async def upload_picture(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported image type.")
    # Reject oversized uploads up front (Content-Length) so a huge body isn't
    # fully buffered into memory before the size check runs.
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="File too large (max 5 MB).")
    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="File too large (max 5 MB).")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename or "")[1] or ".png"
    fname = f"{current_user.id}_{uuid.uuid4().hex[:8]}{ext}"
    path = os.path.join(UPLOAD_DIR, fname)
    with open(path, "wb") as fh:
        fh.write(content)

    account = account_service.get_or_create_account(db, current_user.id)
    # Store a URL path (forward slashes) so the avatar resolves on every OS;
    # os.path.join yields backslashes on Windows and breaks the image URL.
    account.profile_picture = f"uploads/avatars/{fname}"
    db.add(account)
    db.commit()
    db.refresh(account)
    return _to_read(current_user, account)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    audit_service.log_action(
        db,
        "account_delete",
        user_id=current_user.id,
        detail=current_user.email,
        ip_address=request.client.host if request.client else None,
    )
    uid = current_user.id
    # Core DELETE so DB-level ON DELETE CASCADE removes dependents.
    db.expunge_all()
    db.execute(sa_delete(User).where(User.id == uid))
    db.commit()
