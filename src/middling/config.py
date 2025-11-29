"""Application configuration via pydantic-settings."""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # LLM Provider
    model_provider: Literal["openai", "openrouter", "anthropic"] = "openai"
    default_model: str = "gpt-4o-mini"

    # API Keys (loaded from .env)
    openai_api_key: str | None = None
    openrouter_api_key: str | None = None
    anthropic_api_key: str | None = None

    # OpenRouter extras
    openrouter_site_url: str = "https://github.com/middling-co"
    openrouter_app_name: str = "Middling Company"

    # Database
    database_url: str = "sqlite:///./middling.db"

    # App
    debug: bool = False


settings = Settings()
