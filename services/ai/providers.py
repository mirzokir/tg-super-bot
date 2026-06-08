"""Supported AI providers and helpers."""

AI_PROVIDERS = ("gemini", "anthropic", "openrouter")
DEFAULT_AI_PROVIDER = "gemini"

PROVIDER_LABELS = {
    "gemini": "Google Gemini",
    "anthropic": "Anthropic Claude",
    "openrouter": "OpenRouter",
}


def normalize_provider(name: str | None) -> str:
    p = (name or DEFAULT_AI_PROVIDER).lower().strip()
    return p if p in AI_PROVIDERS else DEFAULT_AI_PROVIDER
