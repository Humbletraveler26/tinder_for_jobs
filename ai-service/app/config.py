from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """AI Service settings"""

    # Google Cloud
    GCP_PROJECT_ID: str
    GCP_REGION: str = "us-central1"

    # Vertex AI
    VERTEX_AI_MODEL: str = "gemini-1.5-flash"

    # Environment
    ENVIRONMENT: str = "development"

    # Application
    APP_NAME: str = "Tinder for Jobs - AI Service"
    APP_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
