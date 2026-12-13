"""Provider selection. Set LLM_PROVIDER=anthropic|openai."""
from __future__ import annotations

import os
from .base import Provider, ProviderResponse, ToolCall


from .mock import MockProvider


def get_provider(name: str | None = None) -> Provider:
    name = (name or os.environ.get("LLM_PROVIDER", "anthropic")).lower()
    if name == "anthropic":
        from .anthropic_provider import AnthropicProvider
        return AnthropicProvider()
    if name == "openai":
        from .openai_provider import OpenAIProvider
        return OpenAIProvider()
    raise ValueError(f"Unknown provider: {name!r} (use 'anthropic' or 'openai')")


__all__ = ["Provider", "ProviderResponse", "ToolCall", "get_provider", "MockProvider"]

