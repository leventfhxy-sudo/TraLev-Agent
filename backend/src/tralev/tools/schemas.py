from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class ToolResult(BaseModel):
    ok: bool = True
    provider: str
    data: dict[str, Any] | list[Any]
    warning: str | None = None


class GeocodeArgs(BaseModel):
    location: str = Field(..., description="City or place name, for example Tokyo.")
    language: str = Field(default="en", description="Preferred response language.")


class WeatherArgs(BaseModel):
    latitude: float
    longitude: float
    start_date: str = Field(..., description="ISO date, YYYY-MM-DD.")
    end_date: str = Field(..., description="ISO date, YYYY-MM-DD.")


class ExchangeRateArgs(BaseModel):
    amount: float = Field(..., gt=0)
    from_currency: str = Field(default="CNY", min_length=3, max_length=3)
    to_currency: str = Field(..., min_length=3, max_length=3)


class PoiSearchArgs(BaseModel):
    latitude: float
    longitude: float
    radius_meters: int = Field(default=3000, ge=200, le=10000)
    tags: list[str] = Field(default_factory=list)
    limit: int = Field(default=12, ge=1, le=30)


class RouteEstimateArgs(BaseModel):
    origin_latitude: float
    origin_longitude: float
    destination_latitude: float
    destination_longitude: float
    profile: Literal["walking", "driving"] = "walking"


class ItineraryDraftArgs(BaseModel):
    destination: str
    days: int = Field(..., ge=1, le=30)
    budget_amount: float = Field(..., gt=0)
    budget_currency: str = Field(default="CNY", min_length=3, max_length=3)
    preferences: list[str] = Field(default_factory=list)
    weather_summary: str | None = None
    poi_summary: str | None = None
    exchange_summary: str | None = None
