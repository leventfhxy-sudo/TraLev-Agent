from __future__ import annotations

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from tralev.core.config import get_settings
from tralev.tools.registry import TravelToolRegistry

mcp = FastMCP("tralev")
registry = TravelToolRegistry(get_settings())


@mcp.tool()
async def geocode_location(location: str, language: str = "en") -> str:
    """Resolve a destination or place name into latitude, longitude, country, and timezone."""
    return await _call("geocode_location", {"location": location, "language": language})


@mcp.tool()
async def get_weather_forecast(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
) -> str:
    """Fetch daily weather forecast for a coordinate and date range."""
    return await _call(
        "get_weather_forecast",
        {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": start_date,
            "end_date": end_date,
        },
    )


@mcp.tool()
async def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert a travel budget between currencies using a recent exchange rate."""
    return await _call(
        "convert_currency",
        {
            "amount": amount,
            "from_currency": from_currency,
            "to_currency": to_currency,
        },
    )


@mcp.tool()
async def search_pois(
    latitude: float,
    longitude: float,
    radius_meters: int = 3000,
    tags_json: str = "[]",
    limit: int = 12,
) -> str:
    """Search nearby OpenStreetMap POIs, including opening_hours when available."""
    try:
        tags = json.loads(tags_json)
    except json.JSONDecodeError:
        tags = []
    return await _call(
        "search_pois",
        {
            "latitude": latitude,
            "longitude": longitude,
            "radius_meters": radius_meters,
            "tags": tags,
            "limit": limit,
        },
    )


@mcp.tool()
async def estimate_route(
    origin_latitude: float,
    origin_longitude: float,
    destination_latitude: float,
    destination_longitude: float,
    profile: str = "walking",
) -> str:
    """Estimate walking or driving distance and duration between two coordinates."""
    return await _call(
        "estimate_route",
        {
            "origin_latitude": origin_latitude,
            "origin_longitude": origin_longitude,
            "destination_latitude": destination_latitude,
            "destination_longitude": destination_longitude,
            "profile": profile,
        },
    )


@mcp.tool()
async def draft_itinerary_outline(
    destination: str,
    days: int,
    budget_amount: float,
    budget_currency: str = "CNY",
    preferences_json: str = "[]",
) -> str:
    """Create a local planning outline with budget split and itinerary rules."""
    try:
        preferences = json.loads(preferences_json)
    except json.JSONDecodeError:
        preferences = []
    return await _call(
        "draft_itinerary_outline",
        {
            "destination": destination,
            "days": days,
            "budget_amount": budget_amount,
            "budget_currency": budget_currency,
            "preferences": preferences,
        },
    )


async def _call(name: str, arguments: dict[str, Any]) -> str:
    result = await registry.call(name, arguments)
    return result.model_dump_json(indent=2)


if __name__ == "__main__":
    mcp.run()
