"""Helpers for the UserAccount extension row."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import UserAccount


def get_account(db: Session, user_id: int) -> UserAccount | None:
    return db.scalar(select(UserAccount).where(UserAccount.user_id == user_id))


def get_or_create_account(db: Session, user_id: int) -> UserAccount:
    account = get_account(db, user_id)
    if account is None:
        account = UserAccount(user_id=user_id)
        db.add(account)
        db.commit()
        db.refresh(account)
    return account
