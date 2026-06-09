# Architecture

Tralev is split into three local processes during development:

```text
React UI -> FastAPI backend -> DeepSeek API
                         -> weather/geocoding/exchange/POI/routing tools
MCP client -> local MCP server -> same travel tool services
```

## Backend Responsibilities

- Validate trip requests.
- Keep provider API credentials server-side.
- Orchestrate DeepSeek tool calling.
- Execute external tools through typed Pydantic schemas.
- Return either a clarification question or a Markdown itinerary.

## Agent Loop

1. Accept a natural-language travel request.
2. Detect whether a concrete travel date is present.
3. If no date is present, return a clarification request.
4. Send the request to DeepSeek with tool definitions.
5. Execute requested tool calls.
6. Send tool results back to DeepSeek.
7. Return Markdown itinerary plus tool-call metadata.

## External Data Sources

- Open-Meteo: weather and geocoding.
- Frankfurter: exchange rates.
- OpenStreetMap Overpass: POI and opening-hours tags.
- OSRM: route duration estimates.

## Design Boundaries

- Public transport is described as guidance only in MVP.
- Opening hours are best-effort because OSM coverage varies by city and POI.
- Budget numbers are estimates, not financial guarantees.
