"""Module 4: reminders and notification settings."""
from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class Reminder(Base):
    __tablename__ = "reminders"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    type: Mapped[str] = mapped_column(String(20), nullable=False)  # workout/water/...
    time: Mapped[str] = mapped_column(String(5), nullable=False)  # "HH:MM"
    frequency: Mapped[str] = mapped_column(
        String(10), default="daily", nullable=False
    )
    message: Mapped[str | None] = mapped_column(String(255), nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    user = relationship("User", backref="reminders")


class NotificationSetting(Base):
    __tablename__ = "notification_settings"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    workout_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    water_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    meal_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    weight_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    goal_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    email_enabled: Mapped[bool] = mapped_column(Boolean, default=False)

    user = relationship("User", backref="notification_setting")
