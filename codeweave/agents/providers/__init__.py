"""Provider 实现与自动加载。"""
from codeweave.agents.provider import ProviderRegistry

_LOADED = False


def load_providers() -> None:
    global _LOADED
    if _LOADED:
        return
    from codeweave.agents.providers import (  # noqa: F401
        openai, anthropic, deepseek, qwen, kimi, glm, gemini, ollama, mock,
    )
    _LOADED = True


__all__ = ["load_providers"]
