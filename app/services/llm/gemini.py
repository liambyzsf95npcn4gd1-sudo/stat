import google.generativeai as genai
from app.core.config import settings
from app.services.llm.base import LLMProvider
from typing import List
import logging

logger = logging.getLogger(__name__)

class GeminiProvider(LLMProvider):
    def __init__(self):
        api_key = settings.GEMINI_API_KEY.get_secret_value() if settings.GEMINI_API_KEY else None
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required for GeminiProvider")

        genai.configure(api_key=api_key)
        self.generation_model = genai.GenerativeModel(settings.MODEL_NAME)
        self.embedding_model_name = settings.EMBEDDING_MODEL_NAME

    async def get_embedding(self, text: str) -> List[float]:
        try:
            logger.info(f"Generating embedding with {self.embedding_model_name}")
            result = await genai.embed_content_async(
                model=self.embedding_model_name,
                content=text,
                task_type="retrieval_document" # or retrieval_query depending on context, but default is generic
            )
            return result['embedding']
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise

    async def generate_text(self, prompt: str, temperature: float = 0.7) -> str:
        try:
            logger.info(f"Generating text with {settings.MODEL_NAME}")
            # Configure generation config
            config = genai.types.GenerationConfig(temperature=temperature)

            response = await self.generation_model.generate_content_async(
                prompt,
                generation_config=config
            )
            return response.text
        except Exception as e:
            logger.error(f"Error generating text: {e}")
            raise
