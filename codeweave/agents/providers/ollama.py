"""Ollama 本地模型 Provider（OpenAI 兼容）。"""
from codeweave.agents.provider import OpenAICompatProvider, ProviderRegistry


@ProviderRegistry.register
class OllamaProvider(OpenAICompatProvider):
    name = "ollama"
    base_url = "http://localhost:11434/v1"
    default_model = "qwen2.5:7b"
    env_key = "OLLAMA_API_KEY"   # 本地通常无需 key

    def __init__(self, api_key: str = "", base_url: str = "", model: str = "", timeout: int = 120):
        # Ollama 无需鉴权，但允许透传
        super().__init__(api_key=api_key or "ollama", base_url=base_url, model=model, timeout=timeout)
