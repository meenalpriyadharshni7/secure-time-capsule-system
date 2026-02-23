# models/capsule.py

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Capsule(Base):
    __tablename__ = "capsules"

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
    # Encrypted Text Content
    # -------------------------
    title = Column(String(200), nullable=False)
    encrypted_content = Column(Text, nullable=False)

    # -------------------------
    # Encrypted Media Storage
    # -------------------------
    media_url = Column(String, nullable=True)   # encrypted file path
    media_type = Column(String, nullable=True)  # image | video | other

    # -------------------------
    # Time Lock Control
    # -------------------------
    unlock_at = Column(DateTime(timezone=True), nullable=False)
    opened_at = Column(DateTime(timezone=True), nullable=True)

    # -------------------------
    # State
    # -------------------------
    is_opened = Column(Boolean, default=False)

    # -------------------------
    # Metadata
    # -------------------------
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # -------------------------
    # Relationships
    # -------------------------
    user = relationship("User", back_populates="capsules")

    reminders = relationship(
        "Reminder",
        back_populates="capsule",
        cascade="all, delete-orphan"
    )