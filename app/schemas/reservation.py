from pydantic import BaseModel
from datetime import date
from app.schemas.user import UserOut
from app.schemas.car import CarOut


class ReservationCreate(BaseModel):
    car_id: int
    start_time: date
    end_time: date


class ReservationOut(BaseModel):
    id: int
    user: UserOut
    car: CarOut
    start_time: date
    end_time: date

    model_config = {"from_attributes": True}
