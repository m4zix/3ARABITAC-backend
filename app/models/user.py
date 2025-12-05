from sqlalchemy import (
    Column,
    ForeignKey,
    String,
    Integer,
    Boolean,
    TIMESTAMP,
)
from sqlalchemy.sql import text, func
from sqlalchemy.orm import relationship
from app.db.base import Base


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
        TIMESTAMP(timezone=True), server_default=func.now(), nullable=False
    )

    updated_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    role = relationship("Role")
    reservations = relationship("Reservation")
