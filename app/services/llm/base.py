from abc import ABC, abstractmethod
from typing import List, Optional

class LLMProvider(ABC):
    @abstractmethod
    async def get_embedding(self, text: str) -> List[float]:
        """
        Generates an embedding vector for the given text.
        """
        pass

    @abstractmethod
    async def generate_text(self, prompt: str, temperature: float = 0.7) -> str:
        """
        Generates text based on the prompt.
        """
        pass
