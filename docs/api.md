# API

## Health

```http
GET /api/health
```

Response:

```json
{
  "status": "ok",
  "model": "deepseek-v4-flash",
  "local_only": true
}
```

## Plan Trip

```http
POST /api/trips/plan
Content-Type: application/json
```

Request:

```json
{
  "message": "我想 2026 年 10 月 3 日出发，5 天去东京，预算 8000 元，喜欢动漫和美食。",
  "locale": "zh-CN"
}
```

Response when a date is missing:

```json
{
  "status": "needs_clarification",
  "markdown": null,
  "clarification_question": "请补充具体出发日期或旅行日期范围...",
  "tool_calls": []
}
```

Response when completed:

```json
{
  "status": "completed",
  "markdown": "# Tokyo 5-Day Trip...",
  "clarification_question": null,
  "tool_calls": [
    {
      "name": "get_weather_forecast",
      "arguments": {
        "latitude": 35.6895,
        "longitude": 139.6917,
        "start_date": "2026-10-03",
        "end_date": "2026-10-07"
      },
      "ok": true
    }
  ]
}
```
