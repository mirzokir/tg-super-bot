from anthropic import AsyncAnthropic

from config import settings
from services.ai.base import BaseAIClient


class AnthropicClient(BaseAIClient):
    async def ask(self, message: str, system_prompt: str | None = None) -> str:
        if not settings.ANTHROPIC_API_KEY:
            raise RuntimeError("ANTHROPIC_API_KEY is not configured")

        client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        response = await client.messages.create(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=settings.AI_MAX_TOKENS,
            temperature=settings.AI_TEMPERATURE,
            system=system_prompt or "",
            messages=[{"role": "user", "content": message}],
        )

        if not response.content:
            raise RuntimeError("Anthropic returned an empty response")

        return response.content[0].text.strip()
