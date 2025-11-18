from pydantic import BaseModel
from datetime import datetime


class SwipeCreate(BaseModel):
    """Swipe creation schema"""
    job_id: int
    did_like: bool


class SwipeRead(BaseModel):
    """Swipe read schema"""
    id: int
    user_id: int
    job_id: int
    did_like: bool
    swiped_at: datetime

    class Config:
        from_attributes = True
