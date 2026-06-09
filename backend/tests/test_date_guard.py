from datetime import date

from tralev.agent.date_guard import (
    detect_concrete_date,
    infer_trip_date_range,
    is_open_meteo_forecast_range_supported,
)


def test_detects_chinese_date() -> None:
    evidence = detect_concrete_date("我想 2026 年 10 月 3 日出发去东京玩 5 天")

    assert evidence.has_date is True
    assert evidence.extracted_dates == [date(2026, 10, 3)]


def test_missing_date() -> None:
    evidence = detect_concrete_date("我想 5 天去东京，预算 8000 元")

    assert evidence.has_date is False


def test_infers_trip_date_range_from_chinese_request() -> None:
    trip_range = infer_trip_date_range("我想 2026 年 10 月 3 日出发，5 天去东京")

    assert trip_range is not None
    assert trip_range.start_date == date(2026, 10, 3)
    assert trip_range.end_date == date(2026, 10, 7)


def test_open_meteo_forecast_range_blocks_far_future() -> None:
    trip_range = infer_trip_date_range("我想 2026 年 10 月 3 日出发，5 天去东京")

    assert trip_range is not None
    assert is_open_meteo_forecast_range_supported(
        trip_range,
        today=date(2026, 6, 9),
    ) is False
