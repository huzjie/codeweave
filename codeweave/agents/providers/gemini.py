"""Google Gemini Provider。"""
from codeweave.agents.provider import OpenAICompatProvider, ProviderRegistry


@ProviderRegistry.register
class GeminiProvider(OpenAICompatProvider):
    name = "gemini"
    base_url = "https://generativelanguage.googleapis.com/v1beta/openai"
    default_model = "gemini-2.5-flash"
    env_key = "GEMINI_API_KEY"
