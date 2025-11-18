from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""

    # Database
    DATABASE_URL: str

    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Google Cloud Storage
    GCS_BUCKET_NAME: str
    GCP_PROJECT_ID: Optional[str] = None

    # AI Service
    AI_SERVICE_URL: str

    # Environment
    ENVIRONMENT: str = "development"

    # Application
    APP_NAME: str = "Tinder for Jobs API"
    APP_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
