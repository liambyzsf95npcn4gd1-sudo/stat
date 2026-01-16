from app.core.config import settings
from app.services.llm.base import LLMProvider
from app.services.llm.mock import MockProvider

def get_llm_provider() -> LLMProvider:
    if settings.LLM_PROVIDER == "gemini":
        from app.services.llm.gemini import GeminiProvider
        return GeminiProvider()
    else:
        return MockProvider()
