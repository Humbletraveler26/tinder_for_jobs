from pydantic_settings import BaseSettings
from typing import Optional, Literal


class Settings(BaseSettings):
    """AI Service settings"""

    # OpenAI
    OPENAI_API_KEY: str

    # Model Configuration
    OPENAI_MODEL: str = "gpt-5.1"
    REASONING_EFFORT: Literal["none", "low", "medium", "high"] = "none"
    VERBOSITY: Literal["low", "medium", "high"] = "medium"

    # Environment
    ENVIRONMENT: str = "development"

    # Application
    APP_NAME: str = "Tinder for Jobs - AI Service"
    APP_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
