# Local Development

Tralev runs as separate local processes.

## Terminal 1: Backend

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m uvicorn tralev.api.main:app --reload --host 127.0.0.1 --port 8000
```

## Terminal 2: Frontend

```bash
cd frontend
npm install
npm run dev
```

## Terminal 3: MCP Server

```bash
cd backend
.\.venv\Scripts\activate
python -m pip install -e ..\mcp-server
python -m tralev_mcp.server
```

The MCP server is optional for the web app, but it demonstrates standardized tool exposure for MCP-capable clients.
