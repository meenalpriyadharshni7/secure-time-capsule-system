# services/otp_service.py

import random
import hashlib
from datetime import datetime, timedelta, timezone


# -------------------------------------------------
# Generate 6-digit OTP
# -------------------------------------------------
def generate_otp() -> str:
    return str(random.randint(100000, 999999))


# -------------------------------------------------
# Hash OTP (SHA-256)
# -------------------------------------------------
def hash_otp(otp: str) -> str:
    return hashlib.sha256(otp.encode()).hexdigest()


# -------------------------------------------------
# Create OTP for User
# -------------------------------------------------
def create_otp_for_user(user):

    otp = generate_otp()

    # Store hashed OTP
    user.otp_code = hash_otp(otp)

    # Store expiration in UTC (timezone aware)
    user.otp_expires_at = (
        datetime.now(timezone.utc) + timedelta(minutes=5)
    )

    return otp


# -------------------------------------------------
# Verify OTP
# -------------------------------------------------
def verify_otp(user, entered_otp: str) -> bool:

    # If no OTP stored
    if not user.otp_code or not user.otp_expires_at:
        return False

    now = datetime.now(timezone.utc)

    expires_at = user.otp_expires_at

    # Ensure expires_at is timezone aware
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    # Check expiration
    if now > expires_at:
        return False

    # Compare hashed values
    return hash_otp(entered_otp) == user.otp_code