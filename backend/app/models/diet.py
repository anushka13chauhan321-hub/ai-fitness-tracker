"""Diet (meal) ORM model."""
from datetime import date, time

from sqlalchemy import Date, Float, ForeignKey, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class Diet(Base):
    __tablename__ = "diets"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    meal_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    food_name: Mapped[str] = mapped_column(String(255), nullable=False)
    calories: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    protein: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    carbohydrates: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    fats: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    meal_time: Mapped[time | None] = mapped_column(Time, nullable=True)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    user = relationship("User", backref="diets")
