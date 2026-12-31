from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "OpenSource Solution Finder"
    environment: str = "development"
    secret_key: str = "development-only-change-me"
    api_base_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:3000"
    database_url: str = "postgresql+asyncpg://ossf:ossf_dev_password@localhost:5432/ossf"
    redis_url: str = "redis://localhost:6379/0"
    github_token: str = ""
    github_api_base: str = "https://api.github.com"
    ai_default_provider: str = "gemini"
    ai_fallback_provider: str = "ollama"
    ai_allow_remote_fallback: bool = False
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    google_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    gemini_embedding_model: str = "text-embedding-004"
    nvidia_api_key: str = ""
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"
    nvidia_model: str = "meta/llama-3.1-8b-instruct"
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "google/gemini-2.0-flash-exp:free"
    ollama_base_url: str = "http://localhost:11434/v1"
    ollama_api_key: str = "ollama"
    ollama_model: str = "qwen3:4b"
    ollama_embedding_model: str = "nomic-embed-text"
    search_discovery_limit: int = 100
    t1_max_candidates: int = 100
    t2_candidate_pool: int = 25
    manual_shortlist_limit: int = 10
    t1_to_t2_min_score: float = 35
    t2_to_t3_min_score: float = 65
    default_analysis_depth: str = "balanced"
    document_max_bytes: int = 2_000_000
    document_chunk_size: int = 1200
    document_chunk_overlap: int = 150
    github_request_timeout_seconds: int = 20

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()