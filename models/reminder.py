# models/reminder.py

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Reminder(Base):
    __tablename__ = "reminders"

    # -------------------------
    # Primary Key
    # -------------------------
    id = Column(Integer, primary_key=True, index=True)

    # -------------------------
    # Ownership
    # -------------------------
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    # -------------------------
    # Optional Capsule Link
    # -------------------------
    capsule_id = Column(
        Integer,
        ForeignKey("capsules.id", ondelete="SET NULL"),
        nullable=True
    )

    # -------------------------
    # Reminder Content
    # -------------------------
    message = Column(String(500), nullable=False)

    # -------------------------
    # Time Control (Timezone Aware)
    # -------------------------
    scheduled_at = Column(DateTime(timezone=True), nullable=False)
    snoozed_until = Column(DateTime(timezone=True), nullable=True)

    # -------------------------
    # Recurrence Options
    # -------------------------
    recurrence = Column(String(20), default="none")
    # allowed: none | daily | weekly | monthly

    # -------------------------
    # Completion Status
    # -------------------------
    is_completed = Column(Boolean, default=False)

    # -------------------------
    # Metadata
    # -------------------------
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # -------------------------
    # Relationships
    # -------------------------
    user = relationship("User", back_populates="reminders")

    capsule = relationship("Capsule", back_populates="reminders")

    notifications = relationship(
        "Notification",
        back_populates="reminder",
        cascade="all, delete-orphan"
    )