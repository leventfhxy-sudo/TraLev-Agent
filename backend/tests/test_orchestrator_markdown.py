from tralev.agent.orchestrator import _looks_incomplete, _normalize_markdown


def test_detects_missing_requested_day() -> None:
    markdown = """# TraLev 行程规划：东京 5 天

## 4. 每日行程

### Day 1 - 2026-06-15 - 抵达

### Day 2 - 2026-06-16 - 秋叶原

### Day 3 - 2026-06-17 - 浅草

### Day 4 - 2026-06-18 - 涩谷

## 7. 行前准备与实用提示

- 携带雨具和常用药。
"""

    assert _looks_incomplete(markdown, expected_days=5) is True


def test_accepts_complete_chinese_itinerary() -> None:
    markdown = """# TraLev 行程规划：东京 2 天

## 4. 每日行程

### Day 1 - 2026-06-15 - 抵达

### Day 2 - 2026-06-16 - 秋叶原

## 7. 行前准备与实用提示

- 携带折叠伞、移动电源和护照复印件。
- 出发前二次确认热门场馆预约状态。
"""

    assert _looks_incomplete(markdown, expected_days=2) is False


def test_normalizes_compacted_markdown_table_rows() -> None:
    markdown = "| 项目 | 内容 | |---|---| | 目的地 | 东京 |"

    assert _normalize_markdown(markdown) == "| 项目 | 内容 |\n|---|---|\n| 目的地 | 东京 |"


def test_normalizes_daily_time_block_spacing() -> None:
    markdown = "**上午**\n- 计划：浅草寺。**下午**\n- 计划：晴空塔。**晚上**\n- 计划：居酒屋。"

    normalized = _normalize_markdown(markdown)

    assert "浅草寺。\n\n**下午**" in normalized
    assert "晴空塔。\n\n**晚上**" in normalized
