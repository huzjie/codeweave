"""Provider —— LLM 提供商抽象与注册表。"""
from __future__ import annotations

import json
import os
import urllib.request
import urllib.error
from typing import Dict, List, Optional


class Provider:
    """LLM 提供商基类。"""
    name = "base"
    default_model = ""
    env_key = ""

    def complete(self, prompt: str, system: Optional[str] = None,
                 role: str = "coder", **kwargs) -> str:
        raise NotImplementedError

    def chat(self, messages: List[dict], **kwargs) -> str:
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name}, model={self.default_model})"


class OpenAICompatProvider(Provider):
    """OpenAI 兼容接口的通用 Provider（零第三方依赖，用 urllib）。"""

    name = "openai-compat"
    base_url = ""
    default_model = ""
    env_key = ""

    def __init__(self, api_key: str = "", base_url: str = "", model: str = "",
                 timeout: int = 60):
        self.api_key = api_key or os.environ.get(self.env_key, "")
        self.base_url = base_url or self.base_url or os.environ.get(
            f"{self.name.upper()}_BASE_URL", "")
        self.model = model or self.default_model
        self.timeout = timeout

    def _post(self, payload: dict) -> dict:
        if not self.api_key:
            raise RuntimeError(f"{self.name} 缺少 API key（环境变量 {self.env_key}）")
        url = self.base_url.rstrip("/") + "/chat/completions"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST", headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        })
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310
            return json.loads(resp.read().decode("utf-8"))

    def chat(self, messages: List[dict], **kwargs) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", 0.2),
            "max_tokens": kwargs.get("max_tokens", 2048),
        }
        resp = self._post(payload)
        return resp["choices"][0]["message"]["content"]

    def complete(self, prompt: str, system: Optional[str] = None,
                 role: str = "coder", **kwargs) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return self.chat(messages, **kwargs)


class ProviderRegistry:
    """Provider 注册表，按名字解析。"""

    _providers: Dict[str, type] = {}

    @classmethod
    def register(cls, provider_cls: type) -> type:
        cls._providers[provider_cls.name] = provider_cls
        return provider_cls

    @classmethod
    def get(cls, name: str):
        if name not in cls._providers:
            from codeweave.agents.providers import load_providers
            load_providers()
        return cls._providers.get(name)

    @classmethod
    def names(cls) -> List[str]:
        from codeweave.agents.providers import load_providers
        load_providers()
        return sorted(cls._providers.keys())


def get_provider(name: str, **kwargs) -> Provider:
    """按名字实例化 Provider。"""
    from codeweave.agents.providers import load_providers
    load_providers()
    cls = ProviderRegistry._providers.get(name)
    if cls is None:
        raise ValueError(f"unknown provider: {name}")
    return cls(**kwargs)
