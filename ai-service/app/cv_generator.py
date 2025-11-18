import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig
from app.config import settings
from app.prompts import SYSTEM_PROMPT, create_human_prompt
import logging

logger = logging.getLogger(__name__)


class CVGenerator:
    """CV generator using Google Vertex AI"""

    def __init__(self):
        """Initialize Vertex AI"""
        vertexai.init(
            project=settings.GCP_PROJECT_ID,
            location=settings.GCP_REGION
        )
        self.model_name = settings.VERTEX_AI_MODEL
        logger.info(f"Initialized CVGenerator with model: {self.model_name}")

    def generate_customized_cv(
        self,
        base_cv_text: str,
        job_description_text: str
    ) -> tuple[str, int]:
        """
        Generate customized CV using Vertex AI

        Args:
            base_cv_text: User's base CV text
            job_description_text: Job description to tailor CV for

        Returns:
            Tuple of (customized_cv_markdown, tokens_used)

        Raises:
            Exception: If generation fails
        """
        try:
            logger.info("Starting CV generation...")

            # Initialize the model
            model = GenerativeModel(self.model_name)

            # Create the full prompt
            human_prompt = create_human_prompt(base_cv_text, job_description_text)
            full_prompt = f"{SYSTEM_PROMPT}\n\n{human_prompt}"

            # Configure generation parameters
            generation_config = GenerationConfig(
                temperature=0.7,  # Balanced creativity and consistency
                top_p=0.9,
                top_k=40,
                max_output_tokens=2048,  # Enough for a full CV
            )

            # Generate response
            logger.info("Calling Vertex AI...")
            response = model.generate_content(
                full_prompt,
                generation_config=generation_config
            )

            # Extract the generated text
            customized_cv = response.text

            # Get token usage (if available)
            tokens_used = 0
            try:
                if hasattr(response, 'usage_metadata'):
                    tokens_used = response.usage_metadata.total_token_count
            except Exception as e:
                logger.warning(f"Could not get token count: {str(e)}")

            logger.info(f"CV generation successful. Tokens used: {tokens_used}")

            return customized_cv, tokens_used

        except Exception as e:
            logger.error(f"Error generating CV: {str(e)}")
            raise Exception(f"CV generation failed: {str(e)}")


# Singleton instance
cv_generator = CVGenerator()
