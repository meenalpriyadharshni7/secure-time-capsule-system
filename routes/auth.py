from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from schemas.auth import UserRegister, OTPVerifyRequest
from services.auth_service import register_user, login_user
from services.otp_service import verify_otp
from app.database import get_db
from models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ----------------------------------------
# REGISTER (Creates user + Sends OTP)
# ----------------------------------------
@router.post("/register")
def register(payload: UserRegister, db: Session = Depends(get_db)):
    return register_user(
        db=db,
        email=payload.email,
        password=payload.password,
        phone_number=payload.phone_number
    )


# ----------------------------------------
# VERIFY OTP
# ----------------------------------------
@router.post("/verify-otp")
def verify_user_otp(payload: OTPVerifyRequest, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.email == payload.email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if not verify_otp(user, payload.otp):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP"
        )

    user.is_phone_verified = True
    user.otp_code = None
    user.otp_expires_at = None
    user.otp_attempts = 0

    db.commit()

    return {"message": "Phone number verified successfully"}


# ----------------------------------------
# LOGIN
# ----------------------------------------
@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    token = login_user(db, form_data.username, form_data.password)

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    return {
        "access_token": token,
        "token_type": "bearer"
    }