"""Application settings, loaded from environment variables and an optional .env file."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", env_ignore_empty=True)
    anthropic_api_key: SecretStr | None = None
    tavily_api_key: SecretStr | None = None
    llm_model_large: str = "claude-sonnet-5-5"
    llm_model_small: str = "claude-haiku-5-5"
    search_provider: Literal["duckduckgo", "tavily"] = "duckduckgo"
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Build the settings once and reuse them."""
    return Settings()
