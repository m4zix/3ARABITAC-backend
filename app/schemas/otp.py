from pydantic import BaseModel, EmailStr
from app.schemas.token import Token


class OTPRequest(BaseModel):
    email: EmailStr


class OTPVerify(BaseModel):
    email: EmailStr
    otp: str


class ResetPassword(BaseModel):
    new_password: str


class VerifiedOTP(BaseModel):
    message: str
    token: Token
