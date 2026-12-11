"""Configuration for KAVACH API."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="KAVACH_", env_file=".env", extra="ignore")

    app_name: str = "KAVACH Control Plane"
    environment: str = "development"
    database_url: str = "sqlite+aiosqlite:///./kavach.db"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "dev-insecure-change-me"
    cors_origins: list[str] = [
        "http://localhost:3004",
        "http://localhost:3003",
        "http://127.0.0.1:3004",
        "http://127.0.0.1:3003",
    ]


settings = Settings()
