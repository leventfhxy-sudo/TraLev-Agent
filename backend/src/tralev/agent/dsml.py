from __future__ import annotations

import html
import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class DsmlToolCall:
    name: str
    arguments: dict[str, Any]


INVOKE_PATTERN = re.compile(
    r"<｜｜DSML｜｜invoke\s+name=\"(?P<name>[^\"]+)\">\s*"
    r"(?P<body>.*?)"
    r"</｜｜DSML｜｜invoke>",
    re.S,
)
PARAM_PATTERN = re.compile(
    r"<｜｜DSML｜｜parameter\s+name=\"(?P<name>[^\"]+)\"\s+string=\"(?P<string>true|false)\">"
    r"(?P<value>.*?)"
    r"</｜｜DSML｜｜parameter>",
    re.S,
)
TOOL_ALIASES = {
    "get_weather": "get_weather_forecast",
    "weather_at_coordinates": "get_weather_forecast",
    "weather_forecast": "get_weather_forecast",
    "weather": "get_weather_forecast",
    "get_exchange_rate": "convert_currency",
    "currency_conversion": "convert_currency",
    "convert_currency": "convert_currency",
    "exchange_rate": "convert_currency",
    "currency_exchange": "convert_currency",
    "pois_near_coordinates": "search_pois",
    "poi_search": "search_pois",
    "search_poi": "search_pois",
    "nearby_pois": "search_pois",
    "route_estimate": "estimate_route",
    "routing": "estimate_route",
}
ARG_ALIASES = {
    "convert_currency": {
        "from": "from_currency",
        "to": "to_currency",
        "source": "from_currency",
        "target": "to_currency",
        "base": "from_currency",
        "quote": "to_currency",
    },
    "get_weather_forecast": {},
    "search_pois": {
        "radius_m": "radius_meters",
        "radius": "radius_meters",
        "category": "tags",
        "categories": "tags",
        "tag": "tags",
    },
    "estimate_route": {
        "from_latitude": "origin_latitude",
        "from_longitude": "origin_longitude",
        "to_latitude": "destination_latitude",
        "to_longitude": "destination_longitude",
        "destination_lat": "destination_latitude",
        "destination_lon": "destination_longitude",
        "origin_lat": "origin_latitude",
        "origin_lon": "origin_longitude",
    },
}


def parse_dsml_tool_calls(content: str | None) -> list[DsmlToolCall]:
    if not content or "DSML" not in content:
        return []

    calls: list[DsmlToolCall] = []
    for invoke in INVOKE_PATTERN.finditer(content):
        raw_name = invoke.group("name")
        name = TOOL_ALIASES.get(raw_name, raw_name)
        arguments: dict[str, Any] = {}

        for param in PARAM_PATTERN.finditer(invoke.group("body")):
            raw_arg_name = param.group("name")
            arg_name = ARG_ALIASES.get(name, {}).get(raw_arg_name, raw_arg_name)
            arguments[arg_name] = _coerce_value(
                html.unescape(param.group("value").strip()),
                is_string=param.group("string") == "true",
            )

        arguments = _normalize_arguments(name, arguments)

        calls.append(DsmlToolCall(name=name, arguments=arguments))

    return calls


def _coerce_value(value: str, is_string: bool) -> Any:
    if is_string:
        return value
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value


def _normalize_arguments(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "convert_currency":
        arguments.setdefault("amount", 1)
        for key in ("from_currency", "to_currency"):
            if key in arguments and isinstance(arguments[key], str):
                arguments[key] = arguments[key].upper()

    if name == "search_pois":
        tags = arguments.get("tags", [])
        if isinstance(tags, str):
            tags = [tags]
        elif not isinstance(tags, list):
            tags = []
        arguments["tags"] = [str(tag).lower() for tag in tags if str(tag).strip()]

        if "radius_meters" in arguments:
            arguments["radius_meters"] = _clamp_int(arguments["radius_meters"], 200, 10000)

    return arguments


def _clamp_int(value: Any, minimum: int, maximum: int) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        number = minimum
    return max(minimum, min(maximum, number))
