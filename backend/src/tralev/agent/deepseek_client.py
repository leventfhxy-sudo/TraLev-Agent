from __future__ import annotations

from typing import Any

import httpx

from tralev.core.config import Settings


class DeepSeekTimeoutError(RuntimeError):
    """Raised when the model provider does not answer within the configured timeout."""


class DeepSeekClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._base_url = settings.deepseek_base_url.rstrip("/")

    async def create_chat_completion(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        max_tokens: int | None = None,
    ) -> dict[str, Any]:
        if not self._settings.deepseek_api_key:
            raise ValueError("DEEPSEEK_API_KEY is not configured. Set it in backend/.env.")

        payload = {
            "model": self._settings.deepseek_model,
            "messages": messages,
            "temperature": self._settings.deepseek_temperature,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        headers = {
            "Authorization": f"Bearer {self._settings.deepseek_api_key}",
            "Content-Type": "application/json",
        }

        timeout = httpx.Timeout(
            self._settings.deepseek_timeout_seconds,
            connect=10,
        )
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(
                    f"{self._base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
                return response.json()
        except httpx.ReadTimeout as exc:
            raise DeepSeekTimeoutError(
                "DeepSeek did not return before the configured timeout."
            ) from exc
