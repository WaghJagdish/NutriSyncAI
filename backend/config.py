"""
NutriSync AI — Centralized Settings
Reads every value from .env via pydantic-settings.
No credential is ever hardcoded here.
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyHttpUrl, field_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Application ──────────────────────────────────────────
    app_name: str = "NutriSync AI"
    app_env: str = "development"
    app_port: int = 8000
    app_secret_key: str
    debug: bool = False

    # ── Supabase ─────────────────────────────────────────────
    supabase_url: str
    supabase_anon_key: str
    supabase_service_key: str
    database_url: str  # asyncpg-compatible DSN

    # ── Redis ────────────────────────────────────────────────
    redis_url: str = "redis://localhost:6379/0"
    redis_password: str = ""

    # ── Google Fit ───────────────────────────────────────────
    google_fit_client_id: str
    google_fit_client_secret: str
    google_fit_redirect_uri: str

    # ── Google Cloud Vision (optional) ───────────────────────
    google_cloud_project_id: str = ""
    google_application_credentials: str = ""

    # ── LLM Keys ─────────────────────────────────────────────
    openai_api_key: str = ""
    google_gemini_api_key: str

    # ── Expo Push Notifications ──────────────────────────────
    expo_push_access_token: str

    # ── CORS ─────────────────────────────────────────────────
    allowed_origins: str = "http://localhost:3000,http://localhost:19006"

    # ── Logging ──────────────────────────────────────────────
    log_level: str = "INFO"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    """Cached singleton — import this everywhere instead of re-parsing .env."""
    return Settings()
