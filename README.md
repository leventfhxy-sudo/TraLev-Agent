# TraLev

![CI](https://github.com/leventfhxy-sudo/TraLev-Agent/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-green)

TraLev is a local-first AI travel planning agent. It turns a natural-language
trip request into a structured Markdown itinerary by combining an LLM with real
external context: weather, geocoding, POI discovery, route estimates, and
currency conversion.

TraLev 是一个本地优先的 AI 旅游规划 Agent。用户输入类似“我想 5 天去东京，预算
8000 元，喜欢动漫和美食”的需求后，系统会调用真实外部数据源，生成一份格式清晰、
可分享的 Markdown 行程。

## Highlights

- Local-first by default: your DeepSeek API key stays in `backend/.env`.
- Tool-using agent loop with OpenAI-compatible function calling.
- DeepSeek DSML-style tool-call compatibility for provider-specific responses.
- Independent local MCP server for standardized tool access.
- Professional React workspace UI with Markdown itinerary output.
- Weather, currency, POI, and route context from free public data providers.

## Data Sources

- Weather and geocoding: Open-Meteo
- Currency exchange: Frankfurter
- POI search and `opening_hours`: OpenStreetMap Overpass
- Route-time estimates: OSRM

Public data is best-effort. TraLev explicitly marks uncertainty when opening
hours, long-range weather, or route details are unavailable.

## Tech Stack

- Backend: Python 3.11+, FastAPI, Pydantic, httpx
- Agent: DeepSeek OpenAI-compatible Chat Completions
- MCP: Python stdio MCP server
- Frontend: React, Vite, TypeScript, Tailwind CSS
- Tests: pytest, Ruff, Vitest, React Testing Library

## Project Structure

```text
TraLev/
  backend/          FastAPI app, agent loop, tool registry, tests
  frontend/         React + Vite web UI
  mcp-server/       Independent local MCP server
  docs/             Architecture, API, security, sample output
```

## Documentation

- [Architecture](docs/architecture.md)
- [API](docs/api.md)
- [Core prompts](docs/prompts.md)
- [Vibe coding prompts](docs/vibe-coding-prompts.md)
- [Security notes](docs/security.md)

## Quick Start

Prerequisites:

- Python 3.11+
- Node.js 20+
- A DeepSeek API key

Create your local backend environment file:

```powershell
Copy-Item backend\.env.example backend\.env
```

Edit `backend/.env` and set:

```env
DEEPSEEK_API_KEY=your_real_key
```

Run the backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m uvicorn tralev.api.main:app --reload --host 127.0.0.1 --port 8000
```

Run the frontend in another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## Example Request

```text
我想 2026 年 10 月 3 日出发，5 天去东京，预算 8000 元，喜欢动漫和美食，希望交通不要太折腾。
```

If the user does not provide a concrete date, TraLev asks for one before
planning because weather and opening-hour context are date-sensitive.

## MCP Server

The MCP server exposes the same travel tools over stdio for MCP-compatible
clients.

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m pip install -e ..\mcp-server
python -m tralev_mcp.server
```

## Checks

Backend:

```powershell
cd backend
python -m pytest
python -m ruff check .
```

Frontend:

```powershell
cd frontend
npm run test
npm run build
```

## Security

- Do not commit `backend/.env`.
- Do not put `DEEPSEEK_API_KEY` in frontend files.
- Keep the backend bound to `127.0.0.1` for local use.
- Do not expose this project publicly without authentication and rate limits.

See [SECURITY.md](SECURITY.md) and [docs/security.md](docs/security.md).

## License

MIT
