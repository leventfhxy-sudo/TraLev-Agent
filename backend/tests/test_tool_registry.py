from tralev.core.config import Settings
from tralev.tools.registry import TravelToolRegistry


def test_tool_registry_exports_required_tools() -> None:
    registry = TravelToolRegistry(Settings())
    names = {tool["function"]["name"] for tool in registry.tool_specs()}

    assert "get_weather_forecast" in names
    assert "convert_currency" in names
    assert "search_pois" in names
    assert "estimate_route" in names
