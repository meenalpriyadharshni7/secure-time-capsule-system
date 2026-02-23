from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Response
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime, timezone
import os
import uuid

from app.database import get_db
from core.security import get_current_user
from models.capsule import Capsule
from models.user import User
from services.email_service import send_email
from services.crypto_service import (
    encrypt_text,
    decrypt_text,
    encrypt_file,
    decrypt_file
)

router = APIRouter(
    prefix="/capsules",
    tags=["Capsules"]
)

MEDIA_DIR = "secure_media"
os.makedirs(MEDIA_DIR, exist_ok=True)


# -------------------------------------------------
# Helper: derive capsule status
# -------------------------------------------------
def get_capsule_status(capsule: Capsule) -> str:
    now = datetime.now(timezone.utc)

    if capsule.is_opened:
        return "OPENED"
    if now >= capsule.unlock_at:
        return "UNLOCKABLE"
    return "LOCKED"


# -------------------------------------------------
# GET /capsules/
# -------------------------------------------------
@router.get("/")
def list_capsules(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    capsules = db.query(Capsule).filter(
        Capsule.user_id == current_user.id
    ).order_by(Capsule.created_at.desc()).all()

    return [
        {
            "id": c.id,
            "title": c.title,
            "unlock_at": c.unlock_at,
            "status": get_capsule_status(c),
            "media_type": c.media_type,
            "has_media": bool(c.media_url)
        }
        for c in capsules
    ]


# -------------------------------------------------
# POST /capsules/
# -------------------------------------------------
@router.post("/")
async def create_capsule(
    title: str = Form(...),
    content: str = Form(...),
    unlock_at: datetime = Form(...),
    file: UploadFile = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if unlock_at.tzinfo is None:
        raise HTTPException(
            status_code=400,
            detail="unlock_at must include timezone"
        )

    if unlock_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Unlock date must be in the future"
        )

    encrypted_content = encrypt_text(content)

    media_url = None
    media_type = None

    if file:
        file_bytes = await file.read()
        encrypted_bytes = encrypt_file(file_bytes)

        extension = file.filename.split(".")[-1]
        unique_name = f"{uuid.uuid4()}.{extension}"
        file_path = os.path.join(MEDIA_DIR, unique_name)

        with open(file_path, "wb") as buffer:
            buffer.write(encrypted_bytes)

        media_url = file_path
        media_type = file.content_type  # store real content type

    capsule = Capsule(
        user_id=current_user.id,
        title=title,
        encrypted_content=encrypted_content,
        unlock_at=unlock_at,
        media_url=media_url,
        media_type=media_type,
        is_opened=False
    )

    db.add(capsule)
    db.commit()
    db.refresh(capsule)

    return {
        "id": capsule.id,
        "title": capsule.title,
        "unlock_at": capsule.unlock_at,
        "status": "LOCKED"
    }


# -------------------------------------------------
# GET /capsules/{capsule_id}/open
# -------------------------------------------------
@router.get("/{capsule_id}/open")
def open_capsule(
    capsule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    capsule = db.query(Capsule).filter(
        and_(
            Capsule.id == capsule_id,
            Capsule.user_id == current_user.id
        )
    ).first()

    if not capsule:
        raise HTTPException(status_code=404, detail="Capsule not found")

    if datetime.now(timezone.utc) < capsule.unlock_at:
        raise HTTPException(status_code=403, detail="Capsule is still locked")

    decrypted_content = decrypt_text(capsule.encrypted_content)

    # Send email only first time
    if not capsule.is_opened:
        capsule.is_opened = True
        capsule.opened_at = datetime.now(timezone.utc)
        db.commit()

        try:
            send_email(
                current_user.email,
                "🎉 Your Time Capsule Has Been Opened!",
                f"""
Hello,

Your capsule titled '{capsule.title}' has been opened successfully.

Opened at: {capsule.opened_at}

Enjoy reliving your memory 💖
"""
            )
        except Exception as e:
            print("Email sending failed:", e)

    return {
        "id": capsule.id,
        "title": capsule.title,
        "content": decrypted_content,
        "media_available": bool(capsule.media_url),
        "media_type": capsule.media_type,
        "opened_at": capsule.opened_at
    }


# -------------------------------------------------
# GET /capsules/{capsule_id}/media
# -------------------------------------------------
@router.get("/{capsule_id}/media")
def get_capsule_media(
    capsule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    capsule = db.query(Capsule).filter(
        Capsule.id == capsule_id,
        Capsule.user_id == current_user.id
    ).first()

    if not capsule:
        raise HTTPException(status_code=404)

    if not capsule.is_opened:
        raise HTTPException(status_code=403, detail="Capsule locked")

    if not capsule.media_url:
        raise HTTPException(status_code=404, detail="No media found")

    with open(capsule.media_url, "rb") as f:
        encrypted_data = f.read()

    decrypted_data = decrypt_file(encrypted_data)

    # Use stored content type (BEST PRACTICE)
    mime_type = capsule.media_type or "application/octet-stream"

    return Response(
        content=decrypted_data,
        media_type=mime_type
    )