from sqlalchemy import (
    Column,
    ForeignKey,
    String,
    Integer,
    Boolean,
    Text,
    Double,
    TIMESTAMP,
    Date,
)
from sqlalchemy.sql import text
from sqlalchemy.orm import relationship
from .database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(String(32), nullable=False)

    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(32), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    phone_number = Column(String(12), nullable=False)

    role_id = Column(
        Integer, ForeignKey("roles.id", ondelete="CASCADE"), nullable=False, default=2
    )

    is_verified = Column(Boolean, nullable=False, default=False)

    img = Column(
        String(255),
        nullable=False,
        server_default=text(
            "'https://icons.veryicon.com/png/o/miscellaneous/common-area-icons/default-avatar-1.png'"
        ),
    )

    created_at = Column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    updated_at = Column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    role = relationship("Role")
    reservations = relationship("Reservation")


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
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    updated_at = Column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    )

    reservations = relationship("Reservation", back_populates="car")
    images = relationship("CarImage", back_populates="car", cascade="all, delete")


class CarImage(Base):
    __tablename__ = "car_images"

    id = Column(Integer, primary_key=True, index=True)
    car_id = Column(Integer, ForeignKey("cars.id", ondelete="CASCADE"), nullable=False)
    img_url = Column(String(255), nullable=False)

    car = relationship("Car", back_populates="images")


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


class PasswordOTP(Base):
    __tablename__ = "password_otps"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), nullable=False)
    otp = Column(String(6), nullable=False)
    expires_at = Column(TIMESTAMP(timezone=True), nullable=False)

    created_at = Column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
