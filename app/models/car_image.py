from sqlalchemy import (
    Column,
    ForeignKey,
    String,
    Integer,
)
from sqlalchemy.orm import relationship
from app.db.base import Base


class CarImage(Base):
    __tablename__ = "car_images"

    id = Column(Integer, primary_key=True, index=True)
    car_id = Column(Integer, ForeignKey("cars.id", ondelete="CASCADE"), nullable=False)
    img_url = Column(String(255), nullable=False)

    car = relationship("Car", back_populates="images")
