"""Moonshot Kimi Provider。"""
from codeweave.agents.provider import OpenAICompatProvider, ProviderRegistry


@ProviderRegistry.register
class KimiProvider(OpenAICompatProvider):
    name = "kimi"
    base_url = "https://api.moonshot.cn/v1"
    default_model = "moonshot-v1-8k"
    env_key = "KIMI_API_KEY"
