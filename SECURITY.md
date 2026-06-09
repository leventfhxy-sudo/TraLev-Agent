# Security Policy

Tralev is a local-first project. It is not designed to be exposed directly to the
public internet without additional authentication, rate limiting, and monitoring.

## Supported Versions

Security fixes are handled on the `main` branch while the project is in early
development.

## Reporting a Vulnerability

If you find a vulnerability, please open a GitHub issue with a minimal
reproduction and avoid posting secrets, API keys, or private itinerary data.

## Secret Handling

- Keep `DEEPSEEK_API_KEY` in `backend/.env`.
- Never commit `.env` files.
- Never place model provider credentials in frontend files.
- Rotate your key immediately if it was committed or shared accidentally.
