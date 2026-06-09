from tralev.agent.dsml import parse_dsml_tool_calls


def test_parse_dsml_tool_calls_and_aliases() -> None:
    content = """
<｜｜DSML｜｜tool_calls>
<｜｜DSML｜｜invoke name="get_weather">
<｜｜DSML｜｜parameter name="latitude" string="false">35.6895</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="longitude" string="false">139.69171</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="start_date" string="true">2026-06-15</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="end_date" string="true">2026-06-19</｜｜DSML｜｜parameter>
</｜｜DSML｜｜invoke>
<｜｜DSML｜｜invoke name="get_exchange_rate">
<｜｜DSML｜｜parameter name="from" string="true">CNY</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="to" string="true">JPY</｜｜DSML｜｜parameter>
</｜｜DSML｜｜invoke>
</｜｜DSML｜｜tool_calls>
"""

    calls = parse_dsml_tool_calls(content)

    assert calls[0].name == "get_weather_forecast"
    assert calls[0].arguments["latitude"] == 35.6895
    assert calls[1].name == "convert_currency"
    assert calls[1].arguments == {
        "amount": 1,
        "from_currency": "CNY",
        "to_currency": "JPY",
    }


def test_parse_reported_deepseek_dsml_variants() -> None:
    content = """
<｜｜DSML｜｜tool_calls>
<｜｜DSML｜｜invoke name="currency_conversion">
<｜｜DSML｜｜parameter name="source" string="true">CNY</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="target" string="true">JPY</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="amount" string="false">8000</｜｜DSML｜｜parameter>
</｜｜DSML｜｜invoke>
<｜｜DSML｜｜invoke name="weather_at_coordinates">
<｜｜DSML｜｜parameter name="latitude" string="false">35.6895</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="longitude" string="false">139.69171</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="start_date" string="true">2026-06-15</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="end_date" string="true">2026-06-19</｜｜DSML｜｜parameter>
</｜｜DSML｜｜invoke>
<｜｜DSML｜｜invoke name="pois_near_coordinates">
<｜｜DSML｜｜parameter name="latitude" string="false">35.6895</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="longitude" string="false">139.69171</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="category" string="true">anime</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="radius_m" string="false">50000</｜｜DSML｜｜parameter>
<｜｜DSML｜｜parameter name="limit" string="false">10</｜｜DSML｜｜parameter>
</｜｜DSML｜｜invoke>
</｜｜DSML｜｜tool_calls>
"""

    calls = parse_dsml_tool_calls(content)

    assert calls[0].name == "convert_currency"
    assert calls[0].arguments == {
        "amount": 8000,
        "from_currency": "CNY",
        "to_currency": "JPY",
    }
    assert calls[1].name == "get_weather_forecast"
    assert calls[2].name == "search_pois"
    assert calls[2].arguments["tags"] == ["anime"]
    assert calls[2].arguments["radius_meters"] == 10000
