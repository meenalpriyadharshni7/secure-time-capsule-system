from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import timedelta

from models.user import User
from core.security import get_password_hash, verify_password, create_access_token
from services.otp_service import create_otp_for_user
from services.sms_service import send_sms


# ----------------------------------------
# REGISTER USER (With OTP)
# ----------------------------------------
def register_user(db: Session, email: str, password: str, phone_number: str):

    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pw = get_password_hash(password)

    user = User(
        email=email,
        hashed_password=hashed_pw,
        phone_number=phone_number,
        is_phone_verified=False
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    # Generate OTP
    otp = create_otp_for_user(user)

    # SAVE OTP TO DB  
    db.commit()
    db.refresh(user)

    # Send SMS
    send_sms(
        user.phone_number,
        f"""Secure Time Capsule

Your OTP: {otp}
Valid for 5 minutes."""
    )

    return {"message": "User registered successfully. OTP sent to phone."}
# ----------------------------------------
# LOGIN USER
# ----------------------------------------
def login_user(db: Session, email: str, password: str):

    user = db.query(User).filter(User.email == email).first()

    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_phone_verified:
        raise HTTPException(status_code=403, detail="Phone number not verified")

    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=timedelta(minutes=60)
    )

    return access_token