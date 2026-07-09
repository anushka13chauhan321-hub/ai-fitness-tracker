"""Water intake ORM model."""
from datetime import date

from sqlalchemy import Date, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base


class WaterIntake(Base):
    __tablename__ = "water_intakes"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    glasses: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    quantity_ml: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    user = relationship("User", backref="water_intakes")
