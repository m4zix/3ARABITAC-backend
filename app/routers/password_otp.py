from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app import models, schemas, utils
from app.database import get_db
from app.email_service import send_email

router = APIRouter(prefix="/password", tags=["Password Reset via OTP"])


# ---------------------------------------------------------
# 1. REQUEST OTP
# ---------------------------------------------------------
@router.post("/request-otp")
def request_otp(payload: schemas.OTPRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()

    if not user:
        raise HTTPException(status_code=404, detail="Email not found")

    otp = utils.generate_otp()
    expires = datetime.utcnow() + timedelta(minutes=5)

    # Save to database
    otp_entry = models.PasswordOTP(email=payload.email, otp=otp, expires_at=expires)
    db.add(otp_entry)
    db.commit()

    send_email(
        to_email=payload.email,
        subject="Your OTP Code",
        message=f"Your password reset OTP is: {otp}\nValid for 5 minutes.",
    )

    return {"message": "OTP sent successfully to your email"}


# ---------------------------------------------------------
# 2. VERIFY OTP AND RESET PASSWORD
# ---------------------------------------------------------
@router.post("/reset-password")
def reset_password(payload: schemas.OTPVerify, db: Session = Depends(get_db)):
    otp_entry_query = db.query(models.PasswordOTP).filter(
        models.PasswordOTP.email == payload.email
    )
    otp_entry = otp_entry_query.first()
    if not otp_entry:
        raise HTTPException(status_code=400, detail="No OTP found for this email")

    if otp_entry.otp != payload.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")

    if otp_entry.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="OTP expired")

    user = db.query(models.User).filter(models.User.email == payload.email).first()
    user.password = utils.hash(payload.new_password)
    db.commit()
    otp_entry_query.delete()
    db.commit()

    return {"message": "Password reset successfully"}
