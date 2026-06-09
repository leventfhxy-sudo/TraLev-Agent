from __future__ import annotations

from datetime import date
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class TripPlanStatus(StrEnum):
    NEEDS_CLARIFICATION = "needs_clarification"
    COMPLETED = "completed"


class TripPlanRequest(BaseModel):
    message: str = Field(..., min_length=3, max_length=4000)
    locale: str = Field(default="zh-CN", max_length=16)
    max_tool_rounds: int = Field(default=2, ge=1, le=3)


class ToolCallRecord(BaseModel):
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    ok: bool = True


class TripPlanResponse(BaseModel):
    status: TripPlanStatus
    markdown: str | None = None
    clarification_question: str | None = None
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str
    model: str
    local_only: bool


class DateEvidence(BaseModel):
    has_date: bool
    extracted_dates: list[date] = Field(default_factory=list)


class TripDateRange(BaseModel):
    start_date: date
    end_date: date
    days: int
