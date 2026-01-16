import random
from typing import List
from app.services.llm.base import LLMProvider
import logging

logger = logging.getLogger(__name__)

class MockProvider(LLMProvider):
    def __init__(self):
        logger.info("Initialized MockProvider")

    async def get_embedding(self, text: str) -> List[float]:
        # Return a random vector of size 768 (standard-ish)
        # Deterministic based on text length for slight realism in testing
        seed = len(text)
        random.seed(seed)
        return [random.uniform(-1, 1) for _ in range(768)]

    async def generate_text(self, prompt: str, temperature: float = 0.7) -> str:
        return f"[MOCK GENERATION] Response to: {prompt[:50]}..."
