from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    deepseek_api_key: str = Field(default="", validation_alias="DEEPSEEK_API_KEY")
    deepseek_base_url: str = Field(
        default="https://api.deepseek.com",
        validation_alias="DEEPSEEK_BASE_URL",
    )
    deepseek_model: str = Field(default="deepseek-v4-flash", validation_alias="DEEPSEEK_MODEL")
    deepseek_temperature: float = Field(default=0.4, validation_alias="DEEPSEEK_TEMPERATURE")
    deepseek_timeout_seconds: float = Field(
        default=90,
        validation_alias="DEEPSEEK_TIMEOUT_SECONDS",
    )

    allowed_origins_raw: str = Field(
        default="http://127.0.0.1:5173,http://localhost:5173",
        validation_alias="TRALEV_ALLOWED_ORIGINS",
    )

    open_meteo_forecast_url: str = Field(
        default="https://api.open-meteo.com/v1/forecast",
        validation_alias="OPEN_METEO_FORECAST_URL",
    )
    open_meteo_geocoding_url: str = Field(
        default="https://geocoding-api.open-meteo.com/v1/search",
        validation_alias="OPEN_METEO_GEOCODING_URL",
    )
    frankfurter_base_url: str = Field(
        default="https://api.frankfurter.dev/v1",
        validation_alias="FRANKFURTER_BASE_URL",
    )
    overpass_api_url: str = Field(
        default="https://overpass-api.de/api/interpreter",
        validation_alias="OVERPASS_API_URL",
    )
    osrm_base_url: str = Field(
        default="https://router.project-osrm.org",
        validation_alias="OSRM_BASE_URL",
    )
    http_timeout_seconds: float = Field(default=20, validation_alias="HTTP_TIMEOUT_SECONDS")
    data_provider_timeout_seconds: float = Field(
        default=20,
        validation_alias="DATA_PROVIDER_TIMEOUT_SECONDS",
    )

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[3] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("deepseek_temperature")
    @classmethod
    def validate_temperature(cls, value: float) -> float:
        if value < 0 or value > 2:
            raise ValueError("DEEPSEEK_TEMPERATURE must be between 0 and 2.")
        return value

    @field_validator("deepseek_timeout_seconds", "data_provider_timeout_seconds")
    @classmethod
    def validate_timeout(cls, value: float) -> float:
        if value < 5 or value > 240:
            raise ValueError("Timeout values must be between 5 and 240 seconds.")
        return value

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins_raw.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
