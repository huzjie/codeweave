"""智能体基础 —— Agent 与执行结果。"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from codeweave.agents.provider import Provider


class Role(str, Enum):
    PLANNER = "planner"
    CODER = "coder"
    REVIEWER = "reviewer"
    TESTER = "tester"


@dataclass
class AgentResult:
    """一次智能体执行的输出。"""
    text: str = ""
    ok: bool = True
    error: str = ""
    meta: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {"text": self.text, "ok": self.ok, "error": self.error, "meta": self.meta}


class Agent:
    """封装 Provider 与角色的智能体。"""

    def __init__(self, provider: Provider, role: Role = Role.CODER, name: str = ""):
        self.provider = provider
        self.role = role
        self.name = name or f"{role.value}-{provider.name}"

    def run(self, task: str, system: Optional[str] = None, **kwargs) -> AgentResult:
        """执行一个任务，返回文本结果。"""
        try:
            text = self.provider.complete(task, system=system, role=self.role.value, **kwargs)
            return AgentResult(text=text, ok=True)
        except Exception as e:  # noqa: BLE001
            return AgentResult(ok=False, error=str(e))

    def __repr__(self) -> str:
        return f"Agent(name={self.name!r}, role={self.role.value}, provider={self.provider.name})"
