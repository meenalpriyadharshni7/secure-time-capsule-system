from pydantic import BaseModel, EmailStr


# -----------------------------
# REGISTER
# -----------------------------
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    phone_number: str   # REQUIRED for OTP


# -----------------------------
# OTP VERIFY
# -----------------------------
class OTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str


# -----------------------------
# LOGIN (Optional)
# -----------------------------
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# -----------------------------
# RESPONSE
# -----------------------------
class UserResponse(BaseModel):
    id: int
    email: EmailStr

    class Config:
        from_attributes = True