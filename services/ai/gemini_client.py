import httpx

from config import settings
from services.ai.base import BaseAIClient


class GeminiClient(BaseAIClient):
    async def ask(self, message: str, system_prompt: str | None = None) -> str:
        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not configured")

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.GEMINI_MODEL}:generateContent"
        )

        payload: dict = {
            "contents": [{"role": "user", "parts": [{"text": message}]}],
            "generationConfig": {
                "maxOutputTokens": settings.AI_MAX_TOKENS,
                "temperature": settings.AI_TEMPERATURE,
            },
        }
        if system_prompt:
            payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                url,
                params={"key": settings.GEMINI_API_KEY},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        try:
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Gemini returned an empty response") from exc
