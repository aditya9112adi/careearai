"""Application configuration using Pydantic Settings."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "CareerPath AI"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # Database provider: "mongodb" (Atlas) or "sql" (PostgreSQL / SQLite)
    DATABASE_PROVIDER: str = "sql"
    DATABASE_URL: str = f"sqlite:///{(BACKEND_ROOT / 'career_ai.db').as_posix()}"
    MONGODB_URI: str = ""
    MONGODB_DB_NAME: str = "career_ai"

    SECRET_KEY: str = "dev-only-change-me-in-production-careerpath-ai-secret-key-2026"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,https://careearai-jmw9.vercel.app"

    MAX_UPLOAD_SIZE_MB: int = 10
    RESUME_STORAGE_DIR: str = str(PROJECT_ROOT / "storage" / "resumes")
    FAISS_INDEX_DIR: str = str(PROJECT_ROOT / "faiss_index" / "role_index")

    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    USE_SENTENCE_TRANSFORMERS: bool = True
    USE_FAISS: bool = True

    LLM_API_KEY: str = ""
    LLM_API_BASE_URL: str = "https://api.openai.com/v1"
    LLM_MODEL: str = "gpt-4o-mini"
    LLM_TIMEOUT_SECONDS: int = 15

    ADMIN_EMAIL: str = "admin@careerpath.ai"
    ADMIN_PASSWORD: str = "Admin@12345"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip().rstrip("/") for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    @property
    def resume_storage_path(self) -> Path:
        p = Path(self.RESUME_STORAGE_DIR)
        if not p.is_absolute():
            p = (BACKEND_ROOT / p).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def faiss_index_path(self) -> Path:
        p = Path(self.FAISS_INDEX_DIR)
        if not p.is_absolute():
            p = (BACKEND_ROOT / p).resolve()
        p.mkdir(parents=True, exist_ok=True)
        return p


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
