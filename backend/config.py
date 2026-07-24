"""config.py — Central settings loaded from .env via pydantic-settings."""
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── Ollama ────────────────────────────────────────
    ollama_host: str = "http://164.52.202.190:11434"
    llm_model: str = "llama3.2:3b"

    # ── Database ──────────────────────────────────────
    database_url: str = "sqlite:////home/decoders/Documents/fersa/backend/fersa.db"

    # ── Security ──────────────────────────────────────
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    confirm_token_ttl_minutes: int = 10

    # ── ERP ───────────────────────────────────────────
    erp_mode: str = "mock"        # "mock" | "real"
    erp_base_url: str = ""
    erp_api_key: str = ""

    # ── App ───────────────────────────────────────────
    app_env: str = "development"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
