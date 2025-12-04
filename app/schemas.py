from typing import List, Optional
from pydantic import BaseModel, EmailStr, field_validator
from datetime import date, datetime


# Shared Phone Validation Function
def validate_egypt_phone(value: str):
    if not value.isdigit():
        raise ValueError("Phone number must contain digits only")

    if not value.startswith("20"):
        raise ValueError("Phone number must start with '20'")

    if len(value) != 12:
        raise ValueError("Phone number must be exactly 12 digits long")

    return value


# -----------------------------------------------------
# Role Schema
# -----------------------------------------------------
class Role(BaseModel):
    id: int
    role: str


class RoleCreate(BaseModel):
    role: str


class UpdateRole(BaseModel):
    role: Optional[str] = None


# -----------------------------------------------------
# User Schemas
# -----------------------------------------------------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone_number: str

    @field_validator("phone_number")
    def validate_phone(cls, value):
        return validate_egypt_phone(value)


class AdminCreateUser(UserCreate):
    role: str
    is_verified: bool


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone_number: str
    role_id: int
    is_verified: bool
    img: str
    role: Role
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    name: Optional[str] = None
    password: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    img: Optional[str] = None

    @field_validator("phone_number")
    def validate_phone(cls, value):
        return validate_egypt_phone(value)


class AdminUpdateUser(UserUpdate):
    role_id: Optional[int] = None
    is_verified: Optional[bool] = None


# -----------------------------------------------------
# Car Schemas
# -----------------------------------------------------


class CarImageBase(BaseModel):
    img_url: str


class CarImageCreate(CarImageBase):
    pass


class CarImageOut(CarImageBase):
    id: int

    class Config:
        from_attributes = True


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
    img: Optional[str] = None
    images: Optional[List[CarImageCreate]] = None
    brand_logo: Optional[str] = None


# -----------------------------------------------------
# Reservation Schemas
# -----------------------------------------------------
class ReservationCreate(BaseModel):
    user_id: int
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


# -----------------------------------------------------
# Token Schemas
# -----------------------------------------------------


class TokenData(BaseModel):
    id: int
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str


# --------------------------


class OTPRequest(BaseModel):
    email: EmailStr


class OTPVerify(BaseModel):
    email: EmailStr
    otp: str
    new_password: str
