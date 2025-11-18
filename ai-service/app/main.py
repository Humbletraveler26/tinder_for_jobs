from fastapi import FastAPI, HTTPException, status
from app.config import settings
from app.schemas import CVGenerationRequest, CVGenerationResponse, HealthResponse
from app.cv_generator import cv_generator
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI Microservice for CV customization using OpenAI GPT-5.1"
)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Tinder for Jobs - AI Service",
        "version": settings.APP_VERSION,
        "model": settings.OPENAI_MODEL,
        "reasoning_effort": settings.REASONING_EFFORT,
        "verbosity": settings.VERBOSITY,
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse)
def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        service="ai-service",
        model=settings.VERTEX_AI_MODEL
    )


@app.post("/generate/custom-cv", response_model=CVGenerationResponse)
async def generate_custom_cv(request: CVGenerationRequest):
    """
    Generate customized CV based on base CV and job description

    This is the core endpoint that uses OpenAI GPT-5.1 to customize CVs.

    Args:
        request: CV generation request with base_cv_text and job_description_text

    Returns:
        CVGenerationResponse with customized_cv_markdown

    Raises:
        HTTPException: If generation fails
    """
    try:
        logger.info("Received CV generation request")

        # Validate inputs
        if not request.base_cv_text or not request.base_cv_text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="base_cv_text cannot be empty"
            )

        if not request.job_description_text or not request.job_description_text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="job_description_text cannot be empty"
            )

        # Generate customized CV
        customized_cv, tokens_used = cv_generator.generate_customized_cv(
            base_cv_text=request.base_cv_text,
            job_description_text=request.job_description_text
        )

        logger.info("CV generation completed successfully")

        return CVGenerationResponse(
            customized_cv_markdown=customized_cv,
            tokens_used=tokens_used,
            model_used=settings.VERTEX_AI_MODEL
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_custom_cv: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"CV generation failed: {str(e)}"
        )


@app.get("/info")
def get_info():
    """Get service information"""
    return {
        "service": "AI CV Generator",
        "version": settings.APP_VERSION,
        "model": settings.OPENAI_MODEL,
        "reasoning_effort": settings.REASONING_EFFORT,
        "verbosity": settings.VERBOSITY,
        "environment": settings.ENVIRONMENT
    }
