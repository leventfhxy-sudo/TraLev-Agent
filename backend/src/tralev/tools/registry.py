from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from pydantic import BaseModel, ConfigDict, ValidationError

from tralev.core.config import Settings
from tralev.tools.clients import TravelDataTools
from tralev.tools.json_schema import openai_tool_schema
from tralev.tools.schemas import (
    ExchangeRateArgs,
    GeocodeArgs,
    ItineraryDraftArgs,
    PoiSearchArgs,
    RouteEstimateArgs,
    ToolResult,
    WeatherArgs,
)

ToolHandler = Callable[[Any], Awaitable[ToolResult]]


class ToolDefinition(BaseModel):
    name: str
    description: str
    args_model: type[BaseModel]
    handler_name: str

    model_config = ConfigDict(arbitrary_types_allowed=True)


class TravelToolRegistry:
    def __init__(self, settings: Settings) -> None:
        self._tools = TravelDataTools(settings)
        self._definitions = [
            ToolDefinition(
                name="geocode_location",
                description=(
                    "Resolve a destination or place name into latitude, longitude, "
                    "country, and timezone."
                ),
                args_model=GeocodeArgs,
                handler_name="geocode_location",
            ),
            ToolDefinition(
                name="get_weather_forecast",
                description="Fetch daily weather forecast for a coordinate and date range.",
                args_model=WeatherArgs,
                handler_name="get_weather_forecast",
            ),
            ToolDefinition(
                name="convert_currency",
                description="Convert a travel budget using a recent exchange rate.",
                args_model=ExchangeRateArgs,
                handler_name="convert_currency",
            ),
            ToolDefinition(
                name="search_pois",
                description=(
                    "Search nearby OpenStreetMap POIs, including opening_hours "
                    "when available."
                ),
                args_model=PoiSearchArgs,
                handler_name="search_pois",
            ),
            ToolDefinition(
                name="estimate_route",
                description=(
                    "Estimate walking or driving distance and duration between "
                    "two coordinates."
                ),
                args_model=RouteEstimateArgs,
                handler_name="estimate_route",
            ),
            ToolDefinition(
                name="draft_itinerary_outline",
                description="Create a local planning outline with budget and rules.",
                args_model=ItineraryDraftArgs,
                handler_name="draft_itinerary_outline",
            ),
        ]
        self._by_name = {definition.name: definition for definition in self._definitions}

    def tool_specs(self) -> list[dict[str, Any]]:
        return [
            openai_tool_schema(definition.name, definition.description, definition.args_model)
            for definition in self._definitions
        ]

    def mcp_tool_descriptions(self) -> list[ToolDefinition]:
        return self._definitions

    async def call(self, name: str, arguments: dict[str, Any]) -> ToolResult:
        definition = self._by_name.get(name)
        if definition is None:
            return ToolResult(
                ok=False,
                provider="tralev",
                data={},
                warning=f"Unknown tool: {name}",
            )

        try:
            parsed = definition.args_model.model_validate(arguments)
        except ValidationError as exc:
            return ToolResult(
                ok=False,
                provider="tralev",
                data={"errors": exc.errors()},
                warning=f"Invalid arguments for {name}.",
            )

        handler: ToolHandler = getattr(self._tools, definition.handler_name)
        try:
            return await handler(parsed)
        except Exception as exc:
            return ToolResult(
                ok=False,
                provider="tralev",
                data={"error_type": exc.__class__.__name__},
                warning=f"{name} failed: {exc}",
            )
