"""Runtime settings loaded from environment."""
from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    bot_token: str = Field(alias="BOT_TOKEN")
    webhook_url: str | None = Field(default=None, alias="WEBHOOK_URL")
    webhook_secret: str | None = Field(default=None, alias="WEBHOOK_SECRET")

    database_url: str = Field(alias="DATABASE_URL")
    redis_url: str = Field(alias="REDIS_URL")

    stars_enabled: bool = Field(default=True, alias="STARS_ENABLED")
    stripe_secret_key: str | None = Field(default=None, alias="STRIPE_SECRET_KEY")
    stripe_webhook_secret: str | None = Field(default=None, alias="STRIPE_WEBHOOK_SECRET")

    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    idle_tick_interval_seconds: int = Field(default=30, alias="IDLE_TICK_INTERVAL_SECONDS")
    energy_regen_seconds_per_point: int = Field(default=300, alias="ENERGY_REGEN_SECONDS_PER_POINT")


settings = Settings()  # type: ignore[call-arg]
