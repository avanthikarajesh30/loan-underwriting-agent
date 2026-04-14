"""Multi-LLM provider factory for CrewAI agents."""
from __future__ import annotations

from crewai import LLM

from backend.config import settings


class LLMProviderFactory:
    """Creates CrewAI LLM instances for different providers."""

    @staticmethod
    def create(provider: str = None) -> LLM:
        provider = provider or settings.llm_provider

        if provider == "claude":
            return LLM(
                model="anthropic/claude-sonnet-4-20250514",
                api_key=settings.anthropic_api_key,
                max_tokens=4096,
                temperature=0.2,
            )
        elif provider == "openai":
            return LLM(
                model="openai/gpt-4o",
                api_key=settings.openai_api_key,
                temperature=0.2,
            )
        elif provider == "ollama":
            return LLM(
                model=f"ollama/{settings.ollama_model}",
                base_url=settings.ollama_base_url,
            )
        else:
            raise ValueError(
                f"Unknown LLM provider: '{provider}'. "
                f"Valid options: claude, openai, ollama"
            )

    @staticmethod
    def get_available_providers() -> list:
        """Return list of providers with their configuration status."""
        return [
            {
                "name": "claude",
                "configured": bool(settings.anthropic_api_key),
                "model": "claude-sonnet-4-20250514",
            },
            {
                "name": "openai",
                "configured": bool(settings.openai_api_key),
                "model": "gpt-4o",
            },
            {
                "name": "ollama",
                "configured": True,  # Ollama runs locally
                "model": settings.ollama_model,
                "base_url": settings.ollama_base_url,
            },
        ]
