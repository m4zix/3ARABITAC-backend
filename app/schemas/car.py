from typing import List, Optional
from pydantic import BaseModel, field_validator
from datetime import datetime
from app.schemas.car_image import CarImageCreate


class CarCreate(BaseModel):
    brand: str
    model: str
    year: int
    status: str
    price: float
    fuel: str
    engine: str
    transmission: str
    body: str
    description: str
    images: List[CarImageCreate]
    brand_logo: str
    is_available: Optional[bool] = True

    @field_validator("status")
    def validate_status(cls, value):
        if value not in {"A", "B", "C"}:
            raise ValueError("Status must be one of [A, B, C]")
        return value


class CarOut(CarCreate):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CarUpdate(BaseModel):
    brand: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    status: Optional[str] = None
    price: Optional[float] = None
    fuel: Optional[str] = None
    engine: Optional[str] = None
    transmission: Optional[str] = None
    body: Optional[str] = None
    description: Optional[str] = None
    images: Optional[List[CarImageCreate]] = None
    brand_logo: Optional[str] = None
    is_available: Optional[bool] = None
