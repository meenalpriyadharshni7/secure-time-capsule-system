from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class CapsuleCreate(BaseModel):
    title: str
    content: str
    unlock_at: datetime


class CapsuleResponse(BaseModel):
    id: int
    title: str
    unlock_at: datetime
    is_opened: bool
    status: str   # 👈 derived field

    class Config:
        from_attributes = True