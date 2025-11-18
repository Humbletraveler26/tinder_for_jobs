from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import io
import logging

from app.database import get_db
from app.schemas.cv import CVUploadResponse, CVGenerationResponse, GeneratedCVRead
from app.crud import user as user_crud
from app.crud import job as job_crud
from app.crud import generated_cv as cv_crud
from app.core.security import get_current_active_user
from app.models.user import User
from app.services.gcs import gcs_service
from app.services.ai_service import ai_service_client
from app.services.pdf_generator import pdf_generator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/cv", tags=["CV Management"])


@router.post("/upload-base", response_model=CVUploadResponse)
async def upload_base_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Upload user's base CV

    Args:
        file: CV file (PDF or DOCX)
        current_user: Current authenticated user
        db: Database session

    Returns:
        Upload confirmation with GCS path

    Raises:
        HTTPException: If file format is invalid
    """
    # Validate file type
    allowed_extensions = ["pdf", "docx", "doc"]
    file_extension = file.filename.split('.')[-1].lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file format. Allowed: {', '.join(allowed_extensions)}"
        )

    try:
        # Read file content
        content = await file.read()
        file_obj = io.BytesIO(content)

        # Upload to GCS
        gcs_path = gcs_service.upload_base_cv(
            file_obj,
            current_user.id,
            file.filename
        )

        # Update user record
        user_crud.update_user_base_cv(db, current_user.id, gcs_path)

        return CVUploadResponse(
            message="Base CV uploaded successfully",
            gcs_path=gcs_path
        )

    except Exception as e:
        logger.error(f"Error uploading CV: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload CV"
        )


@router.post("/customize/{job_id}", response_model=CVGenerationResponse)
async def customize_cv(
    job_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Generate customized CV for a specific job

    This is the KEY ENDPOINT that calls the AI microservice

    Args:
        job_id: Job ID to customize CV for
        current_user: Current authenticated user
        db: Database session

    Returns:
        Generated CV information

    Raises:
        HTTPException: If job not found, base CV not uploaded, or generation fails
    """
    # Check if user has uploaded base CV
    if not current_user.base_cv_gcs_path:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please upload your base CV first"
        )

    # Check if job exists
    job = job_crud.get_job_by_id(db, job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )

    try:
        # Download base CV from GCS
        base_cv_content = gcs_service.download_file(current_user.base_cv_gcs_path)

        # Extract text from CV (simplified - in production use proper PDF/DOCX parser)
        # For now, we'll use a placeholder
        base_cv_text = f"""
        Sample Base CV Content

        Name: User {current_user.id}
        Email: {current_user.email}

        Experience:
        - Software Engineer with 5 years of experience
        - Proficient in Python, JavaScript, and cloud technologies
        - Strong background in web development and APIs

        Skills:
        - Programming: Python, JavaScript, TypeScript, SQL
        - Frameworks: FastAPI, React, Node.js
        - Cloud: Google Cloud Platform, AWS
        - Tools: Docker, Git, PostgreSQL

        Education:
        - Bachelor's in Computer Science
        """

        # Call AI service to generate customized CV
        logger.info(f"Generating customized CV for user {current_user.id}, job {job_id}")
        ai_response = await ai_service_client.generate_custom_cv(
            base_cv_text=base_cv_text,
            job_description=job.description
        )

        customized_cv_markdown = ai_response.get("customized_cv_markdown", "")

        # Convert markdown to PDF
        pdf_content = pdf_generator.markdown_to_pdf(customized_cv_markdown)

        # Upload generated CV to GCS
        gcs_path = gcs_service.upload_generated_cv(
            content=pdf_content,
            user_id=current_user.id,
            job_id=job_id,
            format="pdf"
        )

        # Save to database
        generated_cv = cv_crud.create_generated_cv(
            db,
            user_id=current_user.id,
            job_id=job_id,
            gcs_path=gcs_path
        )

        logger.info(f"Successfully generated CV {generated_cv.id}")

        return CVGenerationResponse(
            message="CV customized successfully",
            cv_id=generated_cv.id,
            gcs_path=gcs_path,
            job_id=job_id
        )

    except Exception as e:
        logger.error(f"Error generating customized CV: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate customized CV: {str(e)}"
        )


@router.get("/generated", response_model=List[GeneratedCVRead])
def get_generated_cvs(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all generated CVs for current user

    Args:
        current_user: Current authenticated user
        db: Database session

    Returns:
        List of generated CVs
    """
    cvs = cv_crud.get_generated_cvs_by_user(db, current_user.id)
    return cvs


@router.get("/generated/{cv_id}", response_model=GeneratedCVRead)
def get_generated_cv(
    cv_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific generated CV

    Args:
        cv_id: Generated CV ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Generated CV details

    Raises:
        HTTPException: If CV not found or not owned by user
    """
    cv = cv_crud.get_generated_cv_by_id(db, cv_id)

    if not cv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Generated CV not found"
        )

    if cv.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this CV"
        )

    return cv


@router.get("/download/{cv_id}")
def download_generated_cv(
    cv_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get download URL for a generated CV

    Args:
        cv_id: Generated CV ID
        current_user: Current authenticated user
        db: Database session

    Returns:
        Signed URL for downloading the CV

    Raises:
        HTTPException: If CV not found or not owned by user
    """
    cv = cv_crud.get_generated_cv_by_id(db, cv_id)

    if not cv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Generated CV not found"
        )

    if cv.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this CV"
        )

    # Generate signed URL
    signed_url = gcs_service.get_signed_url(cv.gcs_path_to_pdf, expiration_minutes=60)

    return {
        "download_url": signed_url,
        "expires_in_minutes": 60
    }
