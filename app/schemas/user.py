from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime
from app.utils.validators import validate_egypt_phone
from app.schemas.role import Role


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
