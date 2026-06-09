from __future__ import annotations

import json
import re
from typing import Any

from tralev.agent.date_guard import (
    detect_concrete_date,
    infer_trip_date_range,
    is_open_meteo_forecast_range_supported,
    open_meteo_supported_window,
)
from tralev.agent.deepseek_client import DeepSeekClient, DeepSeekTimeoutError
from tralev.agent.dsml import DsmlToolCall, parse_dsml_tool_calls
from tralev.agent.fallback import build_fallback_markdown
from tralev.agent.prompts import FINAL_MARKDOWN_INSTRUCTION, SYSTEM_PROMPT
from tralev.core.config import Settings
from tralev.models.trip import ToolCallRecord, TripPlanRequest, TripPlanResponse, TripPlanStatus
from tralev.tools.registry import TravelToolRegistry


class TravelAgent:
    _DEFAULT_MAX_TOOL_ROUNDS = 2
    _MAX_COMPLETION_ROUNDS = 5

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = DeepSeekClient(settings)
        self._tools = TravelToolRegistry(settings)

    async def plan(self, request: TripPlanRequest) -> TripPlanResponse:
        date_evidence = detect_concrete_date(request.message)
        if not date_evidence.has_date:
            return TripPlanResponse(
                status=TripPlanStatus.NEEDS_CLARIFICATION,
                clarification_question=(
                    "请补充具体出发日期或旅行日期范围，例如："
                    "“2026 年 10 月 3 日出发，玩 5 天”。"
                    "天气和开放时间都依赖具体日期。"
                ),
            )

        trip_range = infer_trip_date_range(request.message)
        if trip_range and not is_open_meteo_forecast_range_supported(trip_range):
            min_date, max_date = open_meteo_supported_window()
            return TripPlanResponse(
                status=TripPlanStatus.NEEDS_CLARIFICATION,
                clarification_question=(
                    "当前免费天气源 Open-Meteo Forecast 只能查询近期天气，"
                    f"本地可用范围约为 {min_date.isoformat()} 到 {max_date.isoformat()}。"
                    f"你输入的行程日期是 {trip_range.start_date.isoformat()} "
                    f"到 {trip_range.end_date.isoformat()}，无法实时查天气。"
                    "请改成近期日期，或明确说明“允许生成无实时天气版本”。"
                ),
            )

        messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": request.message},
        ]

        tool_call_records: list[ToolCallRecord] = []
        markdown = ""

        max_tool_rounds = min(request.max_tool_rounds, self._DEFAULT_MAX_TOOL_ROUNDS)
        for _ in range(max_tool_rounds):
            completion = await self._client.create_chat_completion(
                messages,
                self._tools.tool_specs(),
            )
            assistant_message = completion["choices"][0]["message"]
            messages.append(assistant_message)
            tool_calls = assistant_message.get("tool_calls", []) or []
            dsml_tool_calls = parse_dsml_tool_calls(assistant_message.get("content"))

            if not tool_calls and not dsml_tool_calls:
                markdown = (assistant_message.get("content") or "").strip()
                break

            for tool_call in tool_calls:
                function = tool_call["function"]
                name = function["name"]
                arguments = json.loads(function.get("arguments") or "{}")
                result = await self._tools.call(name, arguments)
                tool_call_records.append(
                    ToolCallRecord(name=name, arguments=arguments, ok=result.ok)
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": result.model_dump_json(),
                    }
                )

            for dsml_call in dsml_tool_calls:
                result = await self._tools.call(dsml_call.name, dsml_call.arguments)
                tool_call_records.append(
                    ToolCallRecord(
                        name=dsml_call.name,
                        arguments=dsml_call.arguments,
                        ok=result.ok,
                    )
                )
                messages.append(
                    {
                        "role": "user",
                        "content": _format_dsml_tool_result(dsml_call, result.model_dump()),
                    }
                )

        expected_days = trip_range.days if trip_range else None
        completion_requirements = ""
        if expected_days:
            completion_requirements = (
                f"\nBackend completeness requirement: include exactly {expected_days} day "
                f"subsections, from Day 1 through Day {expected_days}."
            )

        messages.append(
            {
                "role": "user",
                "content": (
                    FINAL_MARKDOWN_INSTRUCTION
                    + completion_requirements
                    + "\nIf some tool data is missing, finish with explicit caveats."
                ),
            }
        )
        try:
            final = await self._client.create_chat_completion(messages)
        except DeepSeekTimeoutError:
            fallback = build_fallback_markdown(
                request,
                tool_call_records,
                reason="DeepSeek timed out during final Markdown generation.",
            )
            return TripPlanResponse(
                status=TripPlanStatus.COMPLETED,
                markdown=fallback,
                tool_calls=tool_call_records,
            )
        final_message = final["choices"][0]["message"]
        final_content = final_message.get("content", "").strip()
        final_finish_reason = _choice_finish_reason(final)
        final_dsml_calls = parse_dsml_tool_calls(final_content)

        if final_dsml_calls:
            for dsml_call in final_dsml_calls:
                result = await self._tools.call(dsml_call.name, dsml_call.arguments)
                tool_call_records.append(
                    ToolCallRecord(
                        name=dsml_call.name,
                        arguments=dsml_call.arguments,
                        ok=result.ok,
                    )
                )
                messages.append(
                    {
                        "role": "user",
                        "content": _format_dsml_tool_result(dsml_call, result.model_dump()),
                    }
                )
            messages.append(
                {
                    "role": "user",
                    "content": (
                        "Now write the final itinerary in Markdown only. "
                        "Do not include DSML, XML-like tags, or tool-call markup."
                    ),
                }
            )
            try:
                final = await self._client.create_chat_completion(messages)
            except DeepSeekTimeoutError:
                fallback = build_fallback_markdown(
                    request,
                    tool_call_records,
                    reason="DeepSeek timed out after DSML tool execution.",
                )
                return TripPlanResponse(
                    status=TripPlanStatus.COMPLETED,
                    markdown=fallback,
                    tool_calls=tool_call_records,
                )
            final_content = final["choices"][0]["message"].get("content", "").strip()
            final_finish_reason = _choice_finish_reason(final)

        markdown = _strip_dsml(final_content) or markdown
        markdown = _normalize_markdown(markdown)
        markdown = await self._complete_markdown_until_done(
            messages,
            markdown,
            expected_days=expected_days,
            was_truncated=_is_length_finish(final_finish_reason),
        )

        if _looks_incomplete(markdown, expected_days=expected_days):
            fallback = build_fallback_markdown(
                request,
                tool_call_records,
                reason="DeepSeek returned an incomplete itinerary after continuation attempts.",
            )
            markdown = _normalize_markdown(fallback)

        return TripPlanResponse(
            status=TripPlanStatus.COMPLETED,
            markdown=markdown,
            tool_calls=tool_call_records,
        )

    async def _complete_markdown_until_done(
        self,
        messages: list[dict[str, Any]],
        partial: str,
        expected_days: int | None = None,
        was_truncated: bool = False,
    ) -> str:
        markdown = partial
        force_continue = was_truncated and _looks_incomplete(
            markdown,
            expected_days=expected_days,
        )
        for _ in range(self._MAX_COMPLETION_ROUNDS):
            if not force_continue and not _looks_incomplete(markdown, expected_days=expected_days):
                return markdown

            messages.append({"role": "assistant", "content": markdown})
            messages.append(
                {
                    "role": "user",
                    "content": (
                        "The itinerary is incomplete or truncated. Continue exactly from the "
                        "last unfinished point. Finish all missing days and sections through "
                        "'## 7. 行前准备与实用提示'. Do not restart from the beginning. "
                        "Return Markdown only."
                    ),
                }
            )
            try:
                completion = await self._client.create_chat_completion(messages)
            except DeepSeekTimeoutError:
                return markdown

            continuation = completion["choices"][0]["message"].get("content", "").strip()
            if not continuation or "DSML" in continuation:
                return markdown
            markdown = _normalize_markdown(f"{markdown.rstrip()}\n\n{continuation}")
            force_continue = _is_length_finish(_choice_finish_reason(completion))

        return markdown


def _format_dsml_tool_result(call: DsmlToolCall, result: dict[str, Any]) -> str:
    arguments = json.dumps(call.arguments, ensure_ascii=False)
    payload = json.dumps(result, ensure_ascii=False)
    return (
        f"Tool result for {call.name} with arguments {arguments}:\n"
        f"{payload}\n"
        "Continue planning. Do not output DSML tags. Return Markdown only when finished."
    )


def _strip_dsml(content: str) -> str:
    if "DSML" not in content:
        return content.strip()
    return ""


def _choice_finish_reason(completion: dict[str, Any]) -> str | None:
    choices = completion.get("choices") or []
    if not choices:
        return None
    reason = choices[0].get("finish_reason")
    return str(reason) if reason is not None else None


def _is_length_finish(finish_reason: str | None) -> bool:
    return finish_reason in {"length", "max_tokens", "token_limit"}


def _normalize_markdown(markdown: str) -> str:
    markdown = _normalize_compacted_tables(markdown)
    markdown = _normalize_time_block_spacing(markdown)
    return markdown.strip()


def _normalize_compacted_tables(markdown: str) -> str:
    lines: list[str] = []
    for line in markdown.splitlines():
        normalized_line = line.rstrip()
        while "| |" in normalized_line and normalized_line.count("|") >= 6:
            next_line = re.sub(r"\|[ \t]+\|", "|\n|", normalized_line)
            if next_line == normalized_line:
                break
            normalized_line = next_line
        lines.extend(part.strip() for part in normalized_line.splitlines())
    return "\n".join(lines)


def _normalize_time_block_spacing(markdown: str) -> str:
    time_blocks = (
        "上午",
        "下午",
        "晚上",
        "早晨",
        "中午",
        "傍晚",
        "夜间",
        "Morning",
        "Afternoon",
        "Evening",
    )
    normalized = markdown
    for label in time_blocks:
        pattern = rf"(?<!\n\n)(\*\*{re.escape(label)}\*\*)"
        normalized = re.sub(pattern, r"\n\n\1", normalized)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    return normalized


def _looks_incomplete(markdown: str, expected_days: int | None = None) -> bool:
    stripped = markdown.strip()
    if not stripped:
        return True
    final_heading = _find_final_heading(stripped)
    if not final_heading:
        return True
    if expected_days:
        day_headings = re.findall(r"^###\s*Day\s+\d+\b", stripped, flags=re.MULTILINE)
        if len(day_headings) < expected_days:
            return True
        expected_day_prefixes = (
            f"### Day {expected_days} ",
            f"### Day {expected_days} -",
        )
        if not any(prefix in stripped for prefix in expected_day_prefixes):
            return True
    final_section = stripped.split(final_heading, maxsplit=1)[-1].strip()
    if len(final_section) < 20:
        return True
    if stripped.endswith(("，", "、", "；", ",", "-", "|")):
        return True
    return False


def _find_final_heading(markdown: str) -> str | None:
    for heading in ("## 7. 行前准备与实用提示", "## 7. Packing & Practical Notes"):
        if heading in markdown:
            return heading
    return None
