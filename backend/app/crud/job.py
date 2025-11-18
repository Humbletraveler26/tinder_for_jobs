from sqlalchemy.orm import Session
from sqlalchemy import and_, not_, exists
from app.models.job import Job
from app.models.swipe import UserSwipe
from typing import List, Optional


def get_job_by_id(db: Session, job_id: int) -> Optional[Job]:
    """Get job by ID"""
    return db.query(Job).filter(Job.id == job_id).first()


def get_jobs_for_feed(db: Session, user_id: int, limit: int = 10, skip: int = 0) -> List[Job]:
    """
    Get jobs that user hasn't swiped on yet

    Args:
        db: Database session
        user_id: User ID
        limit: Number of jobs to return
        skip: Number of jobs to skip

    Returns:
        List of Job objects
    """
    # Subquery to get job IDs that user has already swiped on
    swiped_jobs = db.query(UserSwipe.job_id).filter(UserSwipe.user_id == user_id).subquery()

    # Get jobs not in swiped_jobs
    jobs = (
        db.query(Job)
        .filter(not_(Job.id.in_(swiped_jobs)))
        .order_by(Job.scraped_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return jobs


def get_liked_jobs(db: Session, user_id: int) -> List[Job]:
    """Get all jobs that user liked"""
    jobs = (
        db.query(Job)
        .join(UserSwipe, Job.id == UserSwipe.job_id)
        .filter(and_(UserSwipe.user_id == user_id, UserSwipe.did_like == True))
        .order_by(UserSwipe.swiped_at.desc())
        .all()
    )

    return jobs
