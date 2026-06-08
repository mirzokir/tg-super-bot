import httpx

from config import settings
from services.ai.base import BaseAIClient


class OpenRouterClient(BaseAIClient):
    async def ask(self, message: str, system_prompt: str | None = None) -> str:
        if not settings.OPENROUTER_API_KEY:
            raise RuntimeError("OPENROUTER_API_KEY is not configured")

        payload = {
            "model": settings.OPENROUTER_MODEL,
            "max_tokens": settings.AI_MAX_TOKENS,
            "temperature": settings.AI_TEMPERATURE,
            "messages": [
                {"role": "system", "content": system_prompt or "Answer briefly and clearly."},
                {"role": "user", "content": message},
            ],
        }

        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()

        try:
            return data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("OpenRouter returned an empty response") from exc
