from sqlalchemy import Column, String, Integer, Boolean, Text, Double, TIMESTAMP
from sqlalchemy.orm import relationship
from app.db.base import Base
from sqlalchemy.sql import func


class Car(Base):
    __tablename__ = "cars"

    id = Column(Integer, primary_key=True, index=True)
    model = Column(String(255), nullable=False)
    year = Column(Integer, nullable=False)
    status = Column(String(1), nullable=False)
    is_available = Column(Boolean, nullable=False, default=True)
    price = Column(Double, nullable=False)
    brand = Column(String(32), nullable=False)
    brand_logo = Column(String(255), nullable=False)
    fuel = Column(String(50), nullable=False)
    body = Column(String(50), nullable=False)
    engine = Column(String(50), nullable=False)
    transmission = Column(String(50), nullable=False)
    description = Column(Text, nullable=False)

    created_at = Column(
        TIMESTAMP(timezone=True), server_default=func.now(), nullable=False
    )

    updated_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    reservations = relationship("Reservation", back_populates="car")
    images = relationship("CarImage", back_populates="car", cascade="all, delete")
