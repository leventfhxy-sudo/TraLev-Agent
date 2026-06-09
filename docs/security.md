# Security

Tralev is designed for local deployment only.

## API Key Handling

- Store `DEEPSEEK_API_KEY` in `backend/.env`.
- Never put the key in frontend environment files.
- `.env` files are ignored by Git.
- `.env.example` contains placeholders only.

## Local Network Boundary

The backend command in the README binds to `127.0.0.1`, not `0.0.0.0`.

Only these frontend origins are allowed by default:

- `http://127.0.0.1:5173`
- `http://localhost:5173`

## Logging

The backend avoids logging authorization headers and API keys. If you add request logging later, make sure to redact:

- `Authorization`
- `DEEPSEEK_API_KEY`
- Full provider URLs containing sensitive query parameters

## Production Warning

Do not expose this project directly to the public internet. A production deployment would need authentication, rate limiting, abuse monitoring, persistent audit logs, and stricter provider quota controls.
