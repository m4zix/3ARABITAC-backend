from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    Date,
)
from sqlalchemy.orm import relationship
from app.db.base import Base


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    start_time = Column(Date, nullable=False)
    end_time = Column(Date, nullable=False)

    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    car_id = Column(Integer, ForeignKey("cars.id", ondelete="CASCADE"), nullable=False)

    user = relationship("User", back_populates="reservations")
    car = relationship("Car", back_populates="reservations")
