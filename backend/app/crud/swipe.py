from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.swipe import UserSwipe
from typing import Optional


def create_swipe(db: Session, user_id: int, job_id: int, did_like: bool) -> Optional[UserSwipe]:
    """
    Create a swipe record

    Args:
        db: Database session
        user_id: User ID
        job_id: Job ID
        did_like: Whether user liked the job

    Returns:
        UserSwipe object or None if already exists
    """
    try:
        swipe = UserSwipe(user_id=user_id, job_id=job_id, did_like=did_like)
        db.add(swipe)
        db.commit()
        db.refresh(swipe)
        return swipe
    except IntegrityError:
        db.rollback()
        return None


def get_user_swipe(db: Session, user_id: int, job_id: int) -> Optional[UserSwipe]:
    """Get a specific user swipe"""
    return db.query(UserSwipe).filter(
        UserSwipe.user_id == user_id,
        UserSwipe.job_id == job_id
    ).first()
