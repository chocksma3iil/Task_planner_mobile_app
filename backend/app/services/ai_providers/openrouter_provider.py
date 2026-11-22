"""OpenRouter AI Provider - remote, OpenAI-compatible chat completions.

Calls https://openrouter.ai/api/v1/chat/completions with a Bearer token.
Requires OPENROUTER_API_KEY in the environment.
"""

import json
import logging
from collections.abc import AsyncIterator
from typing import Any, List

import httpx

from .base import AIProvider, AIProviderError

log = logging.getLogger("task_planner.ai.openrouter")


class OpenRouterProvider(AIProvider):
    """OpenRouter provider - routes requests through OpenRouter's model hub."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = "https://openrouter.ai/api/v1",
        model: str = "meta-llama/llama-3.2-3b-instruct",
        timeout: int = 180,
    ):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        if not self.api_key:
            raise AIProviderError(
                "OPENROUTER_API_KEY is not set. "
                "Get a key at https://openrouter.ai/keys and add it to .env."
            )

    @property
    def model_name(self) -> str:
        return f"openrouter:{self.model}"

    @property
    def supports_local(self) -> bool:
        return False

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def complete(self, prompt: str, **kwargs) -> str:
        """Generate a completion via OpenRouter (OpenAI-compatible format)."""
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3,
            "max_tokens": 2000,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=self._headers(),
                    json=payload,
                )
        except httpx.ConnectError as exc:
            raise AIProviderError(
                "OpenRouter is not reachable. Check your network connection."
            ) from exc
        except httpx.TimeoutException as exc:
            raise AIProviderError(
                "OpenRouter request timed out. Retry or raise AI_TIMEOUT_SECONDS."
            ) from exc

        if resp.status_code == 401:
            raise AIProviderError("OpenRouter API key is invalid.")
        if resp.status_code == 402:
            raise AIProviderError("OpenRouter account has insufficient credits.")
        if resp.status_code == 404:
            raise AIProviderError(
                f"The OpenRouter model '{self.model}' is not available."
            )
        if resp.status_code >= 500:
            raise AIProviderError(
                f"OpenRouter returned HTTP {resp.status_code}. Try again later."
            )
        if resp.status_code >= 400:
            detail = resp.text[:200]
            raise AIProviderError(
                f"OpenRouter request failed (HTTP {resp.status_code}): {detail}"
            )

        try:
            data = resp.json()
        except json.JSONDecodeError as exc:
            raise AIProviderError(
                "OpenRouter returned an invalid response."
            ) from exc

        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise AIProviderError(
                "OpenRouter returned an unexpected response shape."
            ) from exc

    async def stream_complete(self, prompt: str, **kwargs) -> AsyncIterator[str]:
        """Yield one completion (kept for the provider contract)."""
        yield await self.complete(prompt, **kwargs)

    async def embed(self, texts: List[str]) -> List[List[float]]:
        """OpenRouter embeddings are not used by this app."""
        return [[] for _ in texts]
