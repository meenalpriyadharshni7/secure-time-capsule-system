from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # -----------------------------------
    # Core Application Settings
    # -----------------------------------
    DATABASE_URL: str
    CAPSULE_SECRET_KEY: str

    # -----------------------------------
    # Email (Optional - for notifications)
    # -----------------------------------
    SMTP_HOST: str | None = "smtp.gmail.com"
    SMTP_PORT: int | None = 587
    SMTP_USER: str | None = None
    SMTP_PASS: str | None = None

    # -----------------------------------
    # Twilio SMS (Optional)
    # -----------------------------------
    TWILIO_ACCOUNT_SID: str | None = None
    TWILIO_AUTH_TOKEN: str | None = None
    TWILIO_PHONE_NUMBER: str | None = None

    # -----------------------------------
    # JWT (Optional future extension)
    # -----------------------------------
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = True


# Cache settings so they are loaded once
@lru_cache()
def get_settings():
    return Settings()


# Global settings instance
settings = get_settings()