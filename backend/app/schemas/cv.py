from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CVUploadResponse(BaseModel):
    """CV upload response schema"""
    message: str
    gcs_path: str


class CVGenerationRequest(BaseModel):
    """CV generation request schema"""
    job_id: int


class CVGenerationResponse(BaseModel):
    """CV generation response schema"""
    message: str
    cv_id: int
    gcs_path: str
    job_id: int


class GeneratedCVRead(BaseModel):
    """Generated CV read schema"""
    id: int
    user_id: int
    job_id: int
    gcs_path_to_pdf: str
    created_at: datetime

    class Config:
        from_attributes = True
