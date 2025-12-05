from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# DATABASE URL
SQLALCHEMY_DATABASE_URL = f"postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}/{settings.database_name}"

# ENGINE
engine = create_engine(SQLALCHEMY_DATABASE_URL)


# SESSION
SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)
session = SessionLocal()


# Dependency for routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
