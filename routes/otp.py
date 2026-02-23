from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from core.security import get_current_user
from models.user import User
from services.otp_service import create_otp_for_user, verify_otp
from services.sms_service import send_sms

router = APIRouter(
    prefix="/otp",
    tags=["OTP"]
)


@router.post("/send")
def send_otp(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if not current_user.phone_number:
        raise HTTPException(status_code=400, detail="Phone number not set")

    otp = create_otp_for_user(current_user)

    send_sms(
        current_user.phone_number,
        f"Your Secure Time Capsule OTP is: {otp}"
    )

    db.commit()

    return {"message": "OTP sent successfully"}


@router.post("/verify")
def verify_user_otp(
    otp: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if not verify_otp(current_user, otp):
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    current_user.is_phone_verified = True
    current_user.otp_code = None
    current_user.otp_expires_at = None

    db.commit()

    return {"message": "Phone number verified successfully"}