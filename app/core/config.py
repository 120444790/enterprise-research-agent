from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    APP_NAME: str = "Enterprise Research Agent"

    APP_ENV: Literal[
        "development",
        "testing",
        "production",
    ] = "development"

    DEBUG: bool = False

    API_PREFIX: str = "/api/v1"

    HOST: str = "0.0.0.0"

    PORT: int = 8000

    LOG_LEVEL: str = "INFO"

    OPENAI_API_KEY: SecretStr | None = None

    OPENAI_MODEL: str | None = None

    DATABASE_URL: str = (
        "postgresql+asyncpg://"
        "postgres:postgres@localhost:5432/research_agent"
    )

    REDIS_URL: str = "redis://localhost:6379/0"

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()