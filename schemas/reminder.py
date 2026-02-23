from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ReminderCreate(BaseModel):
    message: str
    scheduled_at: datetime
    capsule_id: Optional[int] = None
    recurrence: Optional[str] = "none"


class ReminderResponse(BaseModel):
    id: int
    message: str
    scheduled_at: datetime
    recurrence: str
    is_completed: bool

    class Config:
        from_attributes = True