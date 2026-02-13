"""Configuration module exports."""

from functools import lru_cache

from app.config.settings import Settings

__all__ = ["Settings", "get_settings"]


@lru_cache
def get_settings() -> Settings:
    """
    Get application settings singleton.

    Returns cached Settings instance using lru_cache to ensure
    settings are loaded only once during application lifetime.

    Returns:
        Settings: Immutable application configuration
    """
    return Settings()
