from cryptography.fernet import Fernet, InvalidToken
from core.config import settings
import base64


# -------------------------------------------------
# Validate Fernet Key
# -------------------------------------------------
def _validate_key(key: str) -> bytes:
    try:
        decoded = base64.urlsafe_b64decode(key)
        if len(decoded) != 32:
            raise ValueError
    except Exception:
        raise ValueError(
            "Invalid CAPSULE_SECRET_KEY. Must be 32 url-safe base64 bytes."
        )
    return key.encode()


FERNET_KEY = _validate_key(settings.CAPSULE_SECRET_KEY)
fernet = Fernet(FERNET_KEY)


# -------------------------------------------------
# Encrypt Text
# -------------------------------------------------
def encrypt_text(plain_text: str) -> str:
    if not plain_text:
        raise ValueError("Cannot encrypt empty text")

    return fernet.encrypt(plain_text.encode()).decode()


# -------------------------------------------------
# Decrypt Text
# -------------------------------------------------
def decrypt_text(encrypted_text: str) -> str:
    try:
        return fernet.decrypt(encrypted_text.encode()).decode()
    except InvalidToken:
        raise ValueError("Invalid or corrupted encrypted data")


# -------------------------------------------------
# Encrypt File
# -------------------------------------------------
def encrypt_file(file_bytes: bytes) -> bytes:
    return fernet.encrypt(file_bytes)


# -------------------------------------------------
# Decrypt File
# -------------------------------------------------
def decrypt_file(encrypted_bytes: bytes) -> bytes:
    return fernet.decrypt(encrypted_bytes)