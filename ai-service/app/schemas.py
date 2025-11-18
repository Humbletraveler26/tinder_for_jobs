from pydantic import BaseModel, Field


class CVGenerationRequest(BaseModel):
    """Request schema for CV generation"""
    base_cv_text: str = Field(..., description="User's base CV content as text")
    job_description_text: str = Field(..., description="Job description to tailor CV for")


class CVGenerationResponse(BaseModel):
    """Response schema for CV generation"""
    customized_cv_markdown: str = Field(..., description="Generated CV in markdown format")
    tokens_used: int = Field(default=0, description="Number of tokens used in generation")
    model_used: str = Field(..., description="AI model used for generation")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    service: str
    model: str
