"""OpenAI Provider。"""
from codeweave.agents.provider import OpenAICompatProvider, ProviderRegistry


@ProviderRegistry.register
class OpenAIProvider(OpenAICompatProvider):
    name = "openai"
    base_url = "https://api.openai.com/v1"
    default_model = "gpt-4.1-mini"
    env_key = "OPENAI_API_KEY"
