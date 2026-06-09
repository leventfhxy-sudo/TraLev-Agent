from __future__ import annotations

import re
from datetime import date, timedelta

from tralev.models.trip import DateEvidence, TripDateRange

ISO_DATE_PATTERN = re.compile(
    r"\b(?P<year>20\d{2})[-/.](?P<month>0?[1-9]|1[0-2])"
    r"[-/.](?P<day>0?[1-9]|[12]\d|3[01])\b"
)
MDY_DATE_PATTERN = re.compile(
    r"\b(?P<month>0?[1-9]|1[0-2])[-/.](?P<day>0?[1-9]|[12]\d|3[01])"
    r"[-/.](?P<year>20\d{2})\b"
)
CHINESE_DATE_PATTERN = re.compile(
    r"(?P<year>20\d{2})\s*年\s*(?P<month>0?[1-9]|1[0-2])\s*月\s*"
    r"(?P<day>0?[1-9]|[12]\d|3[01])\s*[日号]?"
)
ENGLISH_DATE_PATTERN = re.compile(
    r"\b(?P<day>\d{1,2})\s*"
    r"(?P<month_name>Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)"
    r"[a-z]*\s+(?P<year>20\d{2})\b",
    re.I,
)
DAY_COUNT_PATTERNS = [
    re.compile(r"(?P<days>\d{1,2})\s*(天|days?)", re.I),
    re.compile(r"(玩|旅行|行程)\s*(?P<days>\d{1,2})\s*(天|days?)", re.I),
]
DATE_PATTERNS = [
    ISO_DATE_PATTERN,
    MDY_DATE_PATTERN,
    CHINESE_DATE_PATTERN,
    ENGLISH_DATE_PATTERN,
    re.compile(
        r"\b\d{1,2}\s*(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)"
        r"[a-z]*\s+20\d{2}\b",
        re.I,
    ),
]
MONTHS = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "sept": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}


def detect_concrete_date(message: str) -> DateEvidence:
    matches: list[str] = []
    for pattern in DATE_PATTERNS:
        matches.extend(match.group(0) for match in pattern.finditer(message))

    parsed_dates = extract_dates(message)

    return DateEvidence(has_date=bool(matches), extracted_dates=parsed_dates)


def infer_trip_date_range(message: str) -> TripDateRange | None:
    dates = extract_dates(message)
    if not dates:
        return None

    days = extract_day_count(message) or 1
    start_date = min(dates)
    end_date = start_date + timedelta(days=days - 1)
    return TripDateRange(start_date=start_date, end_date=end_date, days=days)


def extract_dates(message: str) -> list[date]:
    dates: list[date] = []
    for pattern in (ISO_DATE_PATTERN, MDY_DATE_PATTERN, CHINESE_DATE_PATTERN):
        for match in pattern.finditer(message):
            parsed = _date_from_groups(match.groupdict())
            if parsed:
                dates.append(parsed)

    for match in ENGLISH_DATE_PATTERN.finditer(message):
        month_name = match.group("month_name").lower()
        month = MONTHS.get(month_name[:3]) or MONTHS.get(month_name)
        if month:
            dates.append(date(int(match.group("year")), month, int(match.group("day"))))

    return sorted(set(dates))


def extract_day_count(message: str) -> int | None:
    for pattern in DAY_COUNT_PATTERNS:
        match = pattern.search(message)
        if match:
            days = int(match.group("days"))
            if 1 <= days <= 30:
                return days
    return None


def is_open_meteo_forecast_range_supported(
    trip_range: TripDateRange,
    today: date | None = None,
) -> bool:
    today = today or date.today()
    min_date = today - timedelta(days=92)
    max_date = today + timedelta(days=15)
    return min_date <= trip_range.start_date <= max_date and trip_range.end_date <= max_date


def open_meteo_supported_window(today: date | None = None) -> tuple[date, date]:
    today = today or date.today()
    return today - timedelta(days=92), today + timedelta(days=15)


def _date_from_groups(groups: dict[str, str]) -> date | None:
    try:
        return date(int(groups["year"]), int(groups["month"]), int(groups["day"]))
    except (KeyError, ValueError):
        return None
