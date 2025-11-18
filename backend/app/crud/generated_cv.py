from sqlalchemy.orm import Session
from app.models.generated_cv import GeneratedCV
from typing import List, Optional


def create_generated_cv(
    db: Session,
    user_id: int,
    job_id: int,
    gcs_path: str
) -> GeneratedCV:
    """Create a generated CV record"""
    cv = GeneratedCV(
        user_id=user_id,
        job_id=job_id,
        gcs_path_to_pdf=gcs_path
    )
    db.add(cv)
    db.commit()
    db.refresh(cv)
    return cv


def get_generated_cvs_by_user(db: Session, user_id: int) -> List[GeneratedCV]:
    """Get all generated CVs for a user"""
    return db.query(GeneratedCV).filter(
        GeneratedCV.user_id == user_id
    ).order_by(GeneratedCV.created_at.desc()).all()


def get_generated_cv_by_id(db: Session, cv_id: int) -> Optional[GeneratedCV]:
    """Get a generated CV by ID"""
    return db.query(GeneratedCV).filter(GeneratedCV.id == cv_id).first()


def get_generated_cv_for_job(
    db: Session,
    user_id: int,
    job_id: int
) -> Optional[GeneratedCV]:
    """Get generated CV for a specific user and job"""
    return db.query(GeneratedCV).filter(
        GeneratedCV.user_id == user_id,
        GeneratedCV.job_id == job_id
    ).order_by(GeneratedCV.created_at.desc()).first()
