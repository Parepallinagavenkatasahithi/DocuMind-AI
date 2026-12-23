import logging
import os
from typing import List, Optional

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_DB_FILE = os.path.join(BASE_DIR, "documind.db").replace("\\", "/")
DEFAULT_DB_URL = f"sqlite+aiosqlite:///{DEFAULT_DB_FILE}"
DEFAULT_STORAGE_DIR = os.path.join(BASE_DIR, "storage")
DEFAULT_SECRET_KEY = "documind_dev_secret_key_change_in_production_min32chars"


class Settings(BaseSettings):
    PROJECT_NAME: str = "DocuMind AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Database Settings
    DATABASE_URL: str = DEFAULT_DB_URL
    REDIS_URL: Optional[str] = "redis://localhost:6379/0"

    # JWT Security Settings
    SECRET_KEY: str = DEFAULT_SECRET_KEY
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # File Storage Settings
    STORAGE_DIR: str = DEFAULT_STORAGE_DIR
    MAX_UPLOAD_SIZE_MB: int = 50

    # LLM & Embedding Config
    LLM_PROVIDER: str = "mock"  # mock | openai | gemini
    EMBEDDING_PROVIDER: str = "mock"  # mock | openai | gemini | local
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None

    # Search & RAG Defaults
    VECTOR_TOP_K: int = 5
    HYBRID_SEARCH_WEIGHT: float = 0.5
    CITATION_CONFIDENCE_THRESHOLD: float = 0.65

    # CORS Configuration
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @model_validator(mode="after")
    def _normalize_and_warn(self) -> "Settings":
        if not os.path.isabs(self.STORAGE_DIR):
            self.STORAGE_DIR = os.path.abspath(os.path.join(BASE_DIR, self.STORAGE_DIR))
        if self.ENVIRONMENT.lower() == "production" and self.SECRET_KEY == DEFAULT_SECRET_KEY:
            logger.warning(
                "SECRET_KEY is using the development default in production. Set a strong SECRET_KEY."
            )
        return self


settings = Settings()
