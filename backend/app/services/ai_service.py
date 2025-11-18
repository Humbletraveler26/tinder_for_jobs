import httpx
from app.core.config import settings
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class AIServiceClient:
    """Client for AI microservice"""

    def __init__(self):
        self.base_url = settings.AI_SERVICE_URL
        self.timeout = 120.0  # 2 minutes timeout for CV generation

    async def generate_custom_cv(
        self,
        base_cv_text: str,
        job_description: str
    ) -> Dict[str, str]:
        """
        Call AI service to generate customized CV

        Args:
            base_cv_text: User's base CV text
            job_description: Job description to tailor CV for

        Returns:
            Dictionary with customized_cv_markdown key

        Raises:
            httpx.HTTPError: If the request fails
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/generate/custom-cv",
                    json={
                        "base_cv_text": base_cv_text,
                        "job_description_text": job_description
                    }
                )
                response.raise_for_status()
                return response.json()

            except httpx.HTTPError as e:
                logger.error(f"AI service request failed: {str(e)}")
                raise


# Singleton instance
ai_service_client = AIServiceClient()
