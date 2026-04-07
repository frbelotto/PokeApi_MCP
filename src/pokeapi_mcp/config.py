"""Application configuration for the PokeAPI MCP server."""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables and defaults."""

    model_config = SettingsConfigDict(env_prefix="POKEAPI_MCP_", extra="ignore")

    app_name: str = "pokeapi"
    app_version: str = "0.1.0"
    transport: Literal["stdio", "sse", "streamable-http"] = "streamable-http"
    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    streamable_http_path: str = Field(default="/mcp", min_length=1)
    pokeapi_base_url: str = "https://pokeapi.co/api/v2"
    request_timeout_seconds: float = Field(default=20.0, ge=1.0, le=120.0)
    max_retries: int = Field(default=2, ge=0, le=5)
    cache_ttl_seconds: int = Field(default=300, ge=30, le=3600)
    default_page_limit: int = Field(default=20, ge=1, le=200)
    max_page_limit: int = Field(default=100, ge=1, le=500)
    max_identifier_length: int = Field(default=40, ge=3, le=100)
    max_concurrent_upstream_requests: int = Field(default=10, ge=1, le=100)
    user_agent: str = "pokeapi-mcp/0.1.0"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached settings instance for the current process."""

    return Settings()
