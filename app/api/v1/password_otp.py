from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

from app.schemas.otp import OTPRequest, OTPVerify
from app.db.database import get_db
from app.utils.emails import send_otp_email
from app.services.email_service import send_email
from app.models.user import User
from app.models.password_otp import PasswordOTP
from app.utils.hashing import hash
from app.utils.otp_generator import generate_otp

router = APIRouter(prefix="/password", tags=["Password Reset via OTP"])


# ---------------------------------------------------------
# 1. REQUEST OTP
# ---------------------------------------------------------
@router.post("/request-otp")
def request_otp(payload: OTPRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()

    if not user:
        raise HTTPException(status_code=404, detail="Email not found")

    otp = generate_otp()
    expires = datetime.utcnow() + timedelta(minutes=5)

    # Save to database
    otp_entry = PasswordOTP(email=payload.email, otp=otp, expires_at=expires)
    db.add(otp_entry)
    db.commit()

    send_otp_email(payload.email, user.name, send_email, otp)

    return {"message": "OTP sent successfully to your email"}


# ---------------------------------------------------------
# 2. VERIFY OTP AND RESET PASSWORD
# ---------------------------------------------------------
@router.post("/reset-password")
def reset_password(payload: OTPVerify, db: Session = Depends(get_db)):
    otp_entry_query = db.query(PasswordOTP).filter(PasswordOTP.email == payload.email)
    otp_entry = otp_entry_query.first()
    if not otp_entry:
        raise HTTPException(status_code=400, detail="No OTP found for this email")

    if otp_entry.otp != payload.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")

    if otp_entry.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="OTP expired")

    user = db.query(User).filter(User.email == payload.email).first()
    user.password = hash(payload.new_password)
    db.commit()
    otp_entry_query.delete()
    db.commit()

    return {"message": "Password reset successfully"}
