"""Goal ORM model."""
from datetime import date

from sqlalchemy import Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class Goal(Base):
    __tablename__ = "goals"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    target_weight: Mapped[float | None] = mapped_column(Float, nullable=True)
    target_calories: Mapped[float | None] = mapped_column(Float, nullable=True)
    target_water: Mapped[int | None] = mapped_column(Integer, nullable=True)
    target_workouts_per_week: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    target_steps: Mapped[int | None] = mapped_column(Integer, nullable=True)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(
        String(20), default="active", nullable=False, index=True
    )

    user = relationship("User", backref="goals")
