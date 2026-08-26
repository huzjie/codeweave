"""Anthropic Claude Provider（经 OpenAI 兼容网关，或原生实现）。"""
from codeweave.agents.provider import OpenAICompatProvider, ProviderRegistry


@ProviderRegistry.register
class AnthropicProvider(OpenAICompatProvider):
    name = "anthropic"
    base_url = "https://api.anthropic.com/v1"
    default_model = "claude-sonnet-4-5"
    env_key = "ANTHROPIC_API_KEY"
