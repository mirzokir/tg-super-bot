"""
Universal AI provider layer for the admission assistant.

Active provider: BotSettings `ai_provider` (Super Admin) → .env AI_PROVIDER → gemini.
"""
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from services.ai.anthropic_client import AnthropicClient
from services.ai.base import BaseAIClient
from services.ai.faq import find_faq_answer
from services.ai.gemini_client import GeminiClient
from services.ai.openrouter_client import OpenRouterClient
from services.ai.providers import AI_PROVIDERS, DEFAULT_AI_PROVIDER, normalize_provider


def get_ai_client(provider: str) -> BaseAIClient:
    p = normalize_provider(provider)
    if p == "anthropic":
        return AnthropicClient()
    if p == "openrouter":
        return OpenRouterClient()
    return GeminiClient()


def provider_has_api_key(provider: str) -> bool:
    p = normalize_provider(provider)
    if p == "anthropic":
        return bool(settings.ANTHROPIC_API_KEY)
    if p == "openrouter":
        return bool(settings.OPENROUTER_API_KEY)
    return bool(settings.GEMINI_API_KEY)


async def get_effective_provider(db: AsyncSession | None) -> str:
    if db is not None:
        from services.content_settings import get_ai_provider
        return await get_ai_provider(db)
    return normalize_provider(settings.AI_PROVIDER)


async def is_ai_available(db: AsyncSession | None = None) -> bool:
    provider = await get_effective_provider(db)
    return provider_has_api_key(provider)


async def ask_ai(
    message: str,
    system_prompt: str,
    db: AsyncSession | None = None,
) -> str:
    """Answer a user question via FAQ shortcuts or the configured AI provider."""
    faq_answer = find_faq_answer(message)
    if faq_answer:
        return faq_answer

    provider = await get_effective_provider(db)
    if not provider_has_api_key(provider):
        raise RuntimeError(f"API key not configured for provider: {provider}")

    client = get_ai_client(provider)
    logger.debug(f"AI request via provider={provider}")
    return await client.ask(message, system_prompt=system_prompt)
