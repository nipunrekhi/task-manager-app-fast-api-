from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
    )

    DATABASE_URL: str = ""
    TEST_DATABASE_URL: str = "sqlite:///./test.db"
    SECRET_KEY: str = Field(default="", validation_alias="JWT_SECRET_KEY")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    API_V1_STR: str = "/api/v1"
    JWT_TOKEN_PREFIX: str = "Bearer"
    PROJECT_NAME: str = "FastAPI Todo API"
    BACKEND_CORS_ORIGINS: list[str] = [
        "http://localhost",
        "http://localhost:8080",
        "http://localhost:3000",
    ]

    @field_validator("DATABASE_URL", "SECRET_KEY")
    @classmethod
    def required_from_env(cls, value: str) -> str:
        if not value:
            raise ValueError("must be set in environment or .env file")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
