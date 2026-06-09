from __future__ import annotations

from tralev.models.trip import ToolCallRecord, TripPlanRequest


def build_fallback_markdown(
    request: TripPlanRequest,
    tool_calls: list[ToolCallRecord],
    reason: str,
) -> str:
    successful = [call.name for call in tool_calls if call.ok]
    failed = [call.name for call in tool_calls if not call.ok]
    successful_text = ", ".join(successful) if successful else "none"
    failed_text = ", ".join(failed) if failed else "none"

    return f"""# Tralev Itinerary: Fallback Draft

## 1. Trip Snapshot

| Field | Detail |
|---|---|
| Status | Partial fallback |
| Original Request | {request.message} |
| Reason | {reason} |

## 2. Budget & Currency

| Category | Estimate | Notes |
|---|---:|---|
| Total Budget | TBD | Model timed out before final formatting. |

## 3. Weather-Aware Planning Notes

Tralev collected part of the tool context, but the model timed out while writing
the final itinerary.

## 4. Tool Trace

- Successful tools: {successful_text}
- Failed or incomplete tools: {failed_text}

## 5. POI & Opening-Hours Caveats

- Opening-hours details may be incomplete.
- Retry once to generate the polished itinerary.

## 6. Transport Strategy

- Keep nearby POIs clustered to reduce transfers.
- Avoid relying on this fallback as a final route plan.

## 7. Packing & Practical Notes

Please retry with the same request. If this repeats, shorten the brief or reduce
the number of tool rounds.
"""
