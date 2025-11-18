from openai import OpenAI
from app.config import settings
from app.prompts import SYSTEM_PROMPT, create_human_prompt
import logging

logger = logging.getLogger(__name__)


class CVGenerator:
    """CV generator using OpenAI GPT-5.1"""

    def __init__(self):
        """Initialize OpenAI client"""
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model_name = settings.OPENAI_MODEL
        self.reasoning_effort = settings.REASONING_EFFORT
        self.verbosity = settings.VERBOSITY
        logger.info(f"Initialized CVGenerator with model: {self.model_name}")
        logger.info(f"Reasoning effort: {self.reasoning_effort}, Verbosity: {self.verbosity}")

    def generate_customized_cv(
        self,
        base_cv_text: str,
        job_description_text: str
    ) -> tuple[str, int]:
        """
        Generate customized CV using OpenAI GPT-5.1

        Args:
            base_cv_text: User's base CV text
            job_description_text: Job description to tailor CV for

        Returns:
            Tuple of (customized_cv_markdown, tokens_used)

        Raises:
            Exception: If generation fails
        """
        try:
            logger.info("Starting CV generation with GPT-5.1...")

            # Create the full prompt
            human_prompt = create_human_prompt(base_cv_text, job_description_text)

            # Build messages for chat completion
            messages = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": human_prompt
                }
            ]

            # Call OpenAI GPT-5.1 with new response API
            logger.info("Calling OpenAI GPT-5.1...")
            response = self.client.responses.create(
                model=self.model_name,
                input=messages,
                reasoning={
                    "effort": self.reasoning_effort
                },
                text={
                    "verbosity": self.verbosity
                }
            )

            # Extract the generated text
            customized_cv = response.output_text

            # Get token usage
            tokens_used = 0
            if hasattr(response, 'usage'):
                tokens_used = response.usage.total_tokens

            logger.info(f"CV generation successful. Tokens used: {tokens_used}")

            return customized_cv, tokens_used

        except Exception as e:
            logger.error(f"Error generating CV: {str(e)}")
            raise Exception(f"CV generation failed: {str(e)}")


# Singleton instance
cv_generator = CVGenerator()
