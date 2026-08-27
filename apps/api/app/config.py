from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    app_name: str = "KnowledgeOS API"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    secret_key: str = "change-me-in-production"
    access_token_minutes: int = 60 * 24 * 7
    database_url: str = "postgresql+asyncpg://knowledgeos:knowledgeos@localhost:5432/knowledgeos"
    cors_origins: str = "http://localhost:3000"
    upload_dir: Path = Path("data/uploads")
    max_upload_mb: int = 20
    storage_backend: str = "local"
    supabase_url: str | None = None
    supabase_secret_key: str | None = None
    supabase_service_role_key: str | None = None
    supabase_storage_bucket: str = "knowledgeos-documents"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    ollama_enabled: bool = False
    llm_timeout_seconds: int = 120
    external_llm_base_url: str | None = None
    external_llm_api_key: str | None = None
    external_llm_model: str | None = None

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.environment.lower() != "development":
        insecure_examples = {"change-me-in-production", "replace-with-a-long-random-secret"}
        if settings.secret_key in insecure_examples or len(settings.secret_key) < 32:
            raise RuntimeError("SECRET_KEY must be a unique value of at least 32 characters outside development")
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    return settings
