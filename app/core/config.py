from typing import Literal, Optional
from pydantic_settings import BaseSettings
from pydantic import SecretStr, field_validator
import os

class Settings(BaseSettings):
    # App Config
    APP_NAME: str = "TaskAI"
    DEBUG: bool = True

    # Paths
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    VECTOR_DB_PATH: str = os.path.join(BASE_DIR, "data", "vector_db")
    DATA_STORAGE_PATH: str = os.path.join(BASE_DIR, "data", "files")
    DATABASE_URL: str = f"sqlite:///{os.path.join(BASE_DIR, 'data', 'app.db')}"

    # LLM Config
    LLM_PROVIDER: Literal["mock", "gemini"] = "mock"
    GEMINI_API_KEY: Optional[SecretStr] = None
    MODEL_NAME: str = "gemini-pro"
    EMBEDDING_MODEL_NAME: str = "models/embedding-001"

    # Safety
    ALLOW_EXTERNAL_LLM: bool = False

    @field_validator("GEMINI_API_KEY")
    def validate_api_key(cls, v, info):
        if info.data.get("LLM_PROVIDER") == "gemini" and not v:
            raise ValueError("GEMINI_API_KEY must be set when LLM_PROVIDER is 'gemini'")
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()

# Ensure directories exist
os.makedirs(settings.VECTOR_DB_PATH, exist_ok=True)
os.makedirs(settings.DATA_STORAGE_PATH, exist_ok=True)
os.makedirs(os.path.dirname(settings.DATABASE_URL.replace("sqlite:///", "")), exist_ok=True)
