# Contributing

Thanks for considering a contribution to Tralev.

## Development Principles

- Keep the project local-first.
- Never move model provider API keys into the frontend.
- Prefer typed Pydantic schemas for tools.
- Treat external data as best-effort and disclose uncertainty in itinerary output.
- Keep the UI practical and focused on the planning workflow.

## Backend Checks

```bash
cd backend
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Frontend Checks

```bash
cd frontend
npm install
npm run build
npm run test
```
