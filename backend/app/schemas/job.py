from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class JobBase(BaseModel):
    """Base job schema"""
    title: str
    description: str
    company_name: str
    location: Optional[str] = None
    original_url: str


class JobRead(JobBase):
    """Job read schema"""
    id: int
    scraped_at: datetime

    class Config:
        from_attributes = True


class JobFeedResponse(BaseModel):
    """Job feed response schema"""
    jobs: list[JobRead]
    total: int
    has_more: bool
