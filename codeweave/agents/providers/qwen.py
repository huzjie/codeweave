"""阿里云千问（DashScope 兼容模式）Provider。"""
from codeweave.agents.provider import OpenAICompatProvider, ProviderRegistry


@ProviderRegistry.register
class QwenProvider(OpenAICompatProvider):
    name = "qwen"
    base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    default_model = "qwen-plus"
    env_key = "QWEN_API_KEY"
