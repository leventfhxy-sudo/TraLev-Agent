from __future__ import annotations

from typing import Any

import httpx

from tralev.core.config import Settings
from tralev.tools.schemas import (
    ExchangeRateArgs,
    GeocodeArgs,
    ItineraryDraftArgs,
    PoiSearchArgs,
    RouteEstimateArgs,
    ToolResult,
    WeatherArgs,
)

OSM_TAG_MAP = {
    "anime": ['"shop"~"anime|comics|video_games|toys"'],
    "food": ['"amenity"~"restaurant|cafe|food_court|bar|pub"'],
    "museum": ['"tourism"="museum"'],
    "shopping": ['"shop"'],
    "park": ['"leisure"="park"'],
    "culture": ['"tourism"~"museum|gallery|attraction"'],
}


class TravelDataTools:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def geocode_location(self, args: GeocodeArgs) -> ToolResult:
        async with self._client() as client:
            response = await client.get(
                self._settings.open_meteo_geocoding_url,
                params={
                    "name": args.location,
                    "count": 5,
                    "language": args.language,
                    "format": "json",
                },
            )
            response.raise_for_status()
            payload = response.json()
        results = payload.get("results") or []
        simplified = [
            {
                "name": item.get("name"),
                "country": item.get("country"),
                "latitude": item.get("latitude"),
                "longitude": item.get("longitude"),
                "timezone": item.get("timezone"),
                "admin1": item.get("admin1"),
            }
            for item in results
        ]
        return ToolResult(
            provider="open-meteo-geocoding",
            data={"results": simplified},
            warning=None if simplified else "No geocoding result found.",
        )

    async def get_weather_forecast(self, args: WeatherArgs) -> ToolResult:
        async with self._client() as client:
            response = await client.get(
                self._settings.open_meteo_forecast_url,
                params={
                    "latitude": args.latitude,
                    "longitude": args.longitude,
                    "start_date": args.start_date,
                    "end_date": args.end_date,
                    "daily": [
                        "weather_code",
                        "temperature_2m_max",
                        "temperature_2m_min",
                        "precipitation_probability_max",
                        "precipitation_sum",
                    ],
                    "timezone": "auto",
                },
            )
            response.raise_for_status()
            payload = response.json()
        daily = payload.get("daily", {})
        rows = []
        for index, day in enumerate(daily.get("time", [])):
            rows.append(
                {
                    "date": day,
                    "weather_code": _at(daily, "weather_code", index),
                    "temperature_max_c": _at(daily, "temperature_2m_max", index),
                    "temperature_min_c": _at(daily, "temperature_2m_min", index),
                    "precipitation_probability_max": _at(
                        daily, "precipitation_probability_max", index
                    ),
                    "precipitation_sum_mm": _at(daily, "precipitation_sum", index),
                }
            )
        return ToolResult(provider="open-meteo", data={"daily": rows})

    async def convert_currency(self, args: ExchangeRateArgs) -> ToolResult:
        from_currency = args.from_currency.upper()
        to_currency = args.to_currency.upper()
        async with self._client() as client:
            response = await client.get(
                f"{self._settings.frankfurter_base_url.rstrip('/')}/latest",
                params={
                    "amount": args.amount,
                    "from": from_currency,
                    "to": to_currency,
                },
            )
            response.raise_for_status()
            payload = response.json()
        converted = payload.get("rates", {}).get(to_currency)
        return ToolResult(
            provider="frankfurter",
            data={
                "amount": args.amount,
                "from_currency": from_currency,
                "to_currency": to_currency,
                "converted_amount": converted,
                "date": payload.get("date"),
            },
            warning=None if converted is not None else "No conversion rate returned.",
        )

    async def search_pois(self, args: PoiSearchArgs) -> ToolResult:
        filters = _overpass_filters(args.tags)
        query_parts = []
        for filter_expr in filters:
            query_parts.append(
                f'nwr[{filter_expr}](around:{args.radius_meters},{args.latitude},{args.longitude});'
            )
        query = f"""
        [out:json][timeout:25];
        (
          {' '.join(query_parts)}
        );
        out center tags {args.limit};
        """
        async with self._client() as client:
            response = await client.post(self._settings.overpass_api_url, data={"data": query})
            response.raise_for_status()
            payload = response.json()

        pois = []
        for element in payload.get("elements", [])[: args.limit]:
            tags = element.get("tags", {})
            center = element.get("center", {})
            lat = element.get("lat") or center.get("lat")
            lon = element.get("lon") or center.get("lon")
            name = tags.get("name") or tags.get("name:en") or tags.get("name:ja")
            if not name or lat is None or lon is None:
                continue
            pois.append(
                {
                    "name": name,
                    "latitude": lat,
                    "longitude": lon,
                    "category": _category_from_tags(tags),
                    "opening_hours": tags.get("opening_hours"),
                    "website": tags.get("website"),
                    "source": "openstreetmap",
                }
            )
        return ToolResult(
            provider="overpass",
            data={"pois": pois},
            warning=(
                "Opening hours are best-effort from OpenStreetMap tags."
                if pois
                else "No POIs returned for these tags and radius."
            ),
        )

    async def estimate_route(self, args: RouteEstimateArgs) -> ToolResult:
        profile = "foot" if args.profile == "walking" else "car"
        coordinates = (
            f"{args.origin_longitude},{args.origin_latitude};"
            f"{args.destination_longitude},{args.destination_latitude}"
        )
        async with self._client() as client:
            response = await client.get(
                f"{self._settings.osrm_base_url.rstrip('/')}/route/v1/{profile}/{coordinates}",
                params={"overview": "false", "alternatives": "false", "steps": "false"},
            )
            response.raise_for_status()
            payload = response.json()
        route = (payload.get("routes") or [{}])[0]
        return ToolResult(
            provider="osrm",
            data={
                "profile": args.profile,
                "distance_meters": route.get("distance"),
                "duration_minutes": (
                    round(route["duration"] / 60, 1) if route.get("duration") is not None else None
                ),
            },
            warning="OSRM estimate is not a real-time public transit route.",
        )

    async def draft_itinerary_outline(self, args: ItineraryDraftArgs) -> ToolResult:
        daily_budget = round(args.budget_amount / args.days, 2)
        return ToolResult(
            provider="tralev-local-planner",
            data={
                "destination": args.destination,
                "days": args.days,
                "budget": {
                    "amount": args.budget_amount,
                    "currency": args.budget_currency.upper(),
                    "daily_average": daily_budget,
                    "suggested_split": {
                        "lodging": "35-45%",
                        "food": "20-30%",
                        "local_transport": "10-15%",
                        "tickets_and_experiences": "10-20%",
                        "buffer": "10-15%",
                    },
                },
                "preferences": args.preferences,
                "planning_rules": [
                    "Cluster nearby POIs within the same half-day block.",
                    "Move indoor activities to rainy periods.",
                    "Avoid exact opening-hour claims unless POI data includes opening_hours.",
                    "Keep one backup option per day.",
                ],
                "context": {
                    "weather_summary": args.weather_summary,
                    "poi_summary": args.poi_summary,
                    "exchange_summary": args.exchange_summary,
                },
            },
        )

    def _client(self) -> httpx.AsyncClient:
        timeout = httpx.Timeout(
            self._settings.data_provider_timeout_seconds,
            connect=8,
        )
        return httpx.AsyncClient(
            timeout=timeout,
            headers={"User-Agent": "Tralev/0.1 local travel planner"},
        )


def _at(data: dict[str, list[Any]], key: str, index: int) -> Any:
    values = data.get(key) or []
    return values[index] if index < len(values) else None


def _overpass_filters(tags: list[str]) -> list[str]:
    normalized = [tag.lower().strip() for tag in tags if tag.strip()]
    filters: list[str] = []
    for tag in normalized:
        filters.extend(OSM_TAG_MAP.get(tag, []))
    if not filters:
        filters = [
            '"tourism"~"attraction|museum|gallery"',
            '"amenity"~"restaurant|cafe"',
            '"shop"',
        ]
    return sorted(set(filters))


def _category_from_tags(tags: dict[str, str]) -> str:
    for key in ("tourism", "amenity", "shop", "leisure"):
        if key in tags:
            return f"{key}:{tags[key]}"
    return "poi"
