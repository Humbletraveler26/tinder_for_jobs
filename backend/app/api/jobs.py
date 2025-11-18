from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.job import JobRead, JobFeedResponse
from app.schemas.swipe import SwipeCreate, SwipeRead
from app.crud import job as job_crud
from app.crud import swipe as swipe_crud
from app.core.security import get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("/feed", response_model=JobFeedResponse)
def get_job_feed(
    limit: int = 10,
    skip: int = 0,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get job feed for current user

    Returns jobs that user hasn't swiped on yet

    Args:
        limit: Number of jobs to return (default: 10)
        skip: Number of jobs to skip (default: 0)
        current_user: Current authenticated user
        db: Database session

    Returns:
        Job feed with jobs list and metadata
    """
    jobs = job_crud.get_jobs_for_feed(db, current_user.id, limit=limit, skip=skip)

    # Check if there are more jobs
    has_more = len(jobs) == limit

    return JobFeedResponse(
        jobs=jobs,
        total=len(jobs),
        has_more=has_more
    )


@router.get("/liked", response_model=List[JobRead])
def get_liked_jobs(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all jobs that current user liked

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        List of liked jobs
    """
    jobs = job_crud.get_liked_jobs(db, current_user.id)
    return jobs


@router.post("/swipe", response_model=SwipeRead, status_code=status.HTTP_201_CREATED)
def swipe_job(
    swipe_data: SwipeCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Record a swipe action

    Args:
        swipe_data: Swipe data (job_id, did_like)
        current_user: Current authenticated user
        db: Database session

    Returns:
        Created swipe record

    Raises:
        HTTPException: If job doesn't exist or already swiped
    """
    # Check if job exists
    job = job_crud.get_job_by_id(db, swipe_data.job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )

    # Check if user already swiped on this job
    existing_swipe = swipe_crud.get_user_swipe(db, current_user.id, swipe_data.job_id)
    if existing_swipe:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already swiped on this job"
        )

    # Create swipe
    swipe = swipe_crud.create_swipe(
        db,
        current_user.id,
        swipe_data.job_id,
        swipe_data.did_like
    )

    if not swipe:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create swipe"
        )

    return swipe


@router.get("/{job_id}", response_model=JobRead)
def get_job(
    job_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific job by ID

    Args:
        job_id: Job ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Job details

    Raises:
        HTTPException: If job not found
    """
    job = job_crud.get_job_by_id(db, job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    return job
