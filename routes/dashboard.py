from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.database import get_db
from core.security import get_current_user
from models.capsule import Capsule
from models.user import User

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/")
def dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    now = datetime.now(timezone.utc)

    total = db.query(Capsule).filter(
        Capsule.user_id == current_user.id
    ).count()

    opened = db.query(Capsule).filter(
        Capsule.user_id == current_user.id,
        Capsule.is_opened == True
    ).count()

    unlockable = db.query(Capsule).filter(
        Capsule.user_id == current_user.id,
        Capsule.is_opened == False,
        Capsule.unlock_at <= now
    ).count()

    locked = total - opened - unlockable

    next_unlock = db.query(Capsule.unlock_at).filter(
        Capsule.user_id == current_user.id,
        Capsule.is_opened == False
    ).order_by(Capsule.unlock_at.asc()).first()

    return {
        "total_capsules": total,
        "opened": opened,
        "unlockable": unlockable,
        "locked": locked,
        "next_unlock_at": next_unlock[0] if next_unlock else None
    }