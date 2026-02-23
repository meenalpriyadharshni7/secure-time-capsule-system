from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import asc
from datetime import datetime, timezone, timedelta

from app.database import get_db
from core.security import get_current_user
from models.reminder import Reminder
from models.user import User
from schemas.reminder import ReminderCreate, ReminderResponse

router = APIRouter(
    prefix="/reminders",
    tags=["Reminders"]
)


# -------------------------------------------------
# Helper: Apply recurrence logic
# -------------------------------------------------
def apply_recurrence(reminder: Reminder):
    if reminder.recurrence == "daily":
        reminder.scheduled_at += timedelta(days=1)
    elif reminder.recurrence == "weekly":
        reminder.scheduled_at += timedelta(weeks=1)
    elif reminder.recurrence == "monthly":
        reminder.scheduled_at += timedelta(days=30)
    else:
        reminder.is_completed = True


# -------------------------------------------------
# GET /reminders/
# -------------------------------------------------
@router.get("/", response_model=list[ReminderResponse])
def list_reminders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    reminders = db.query(Reminder).filter(
        Reminder.user_id == current_user.id
    ).order_by(asc(Reminder.scheduled_at)).all()

    return reminders


# -------------------------------------------------
# POST /reminders/
# -------------------------------------------------
@router.post("/", response_model=ReminderResponse)
def create_reminder(
    payload: ReminderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if payload.scheduled_at.tzinfo is None:
        raise HTTPException(
            status_code=400,
            detail="scheduled_at must include timezone"
        )

    if payload.scheduled_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Reminder time must be in the future"
        )

    reminder = Reminder(
        user_id=current_user.id,
        message=payload.message,
        scheduled_at=payload.scheduled_at,
        capsule_id=payload.capsule_id,
        recurrence=payload.recurrence,
        is_completed=False
    )

    db.add(reminder)
    db.commit()
    db.refresh(reminder)

    return reminder


# -------------------------------------------------
# PATCH /reminders/{id}/complete
# -------------------------------------------------
@router.patch("/{reminder_id}/complete")
def complete_reminder(
    reminder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    reminder = db.query(Reminder).filter(
        Reminder.id == reminder_id,
        Reminder.user_id == current_user.id
    ).first()

    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    reminder.is_completed = True
    db.commit()

    return {"message": "Reminder marked as completed"}


# -------------------------------------------------
# PATCH /reminders/{id}/snooze
# -------------------------------------------------
@router.patch("/{reminder_id}/snooze")
def snooze_reminder(
    reminder_id: int,
    minutes: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    reminder = db.query(Reminder).filter(
        Reminder.id == reminder_id,
        Reminder.user_id == current_user.id
    ).first()

    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")

    reminder.scheduled_at += timedelta(minutes=minutes)
    reminder.is_completed = False

    db.commit()

    return {
        "message": f"Snoozed by {minutes} minutes",
        "new_time": reminder.scheduled_at
    }