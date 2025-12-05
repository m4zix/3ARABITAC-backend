from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Import all models here so Alembic / SQLAlchemy can discover them
from app.models.user import User
from app.models.role import Role
from app.models.car import Car
from app.models.reservation import Reservation