"""任务规划 —— 把整体需求拆成模块级子任务（分工）。"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import List, Optional

from codeweave.agents.base import Agent


@dataclass
class SubTask:
    """一个模块级子任务。"""
    path: str
    instruction: str
    language: str = "python"

    def to_dict(self) -> dict:
        return {"path": self.path, "instruction": self.instruction, "language": self.language}

    @classmethod
    def from_dict(cls, d: dict) -> "SubTask":
        return cls(path=d["path"], instruction=d["instruction"], language=d.get("language", "python"))


class TaskPlanner:
    """将需求拆分为子任务；规则模式零依赖，LLM 模式委托给 Agent。"""

    def __init__(self, agent: Optional[Agent] = None):
        self.agent = agent

    def plan(self, requirement: str, existing_files: Optional[List[str]] = None) -> List[SubTask]:
        existing = existing_files or []
        if self.agent is not None and self.agent.provider.name != "mock":
            return self._plan_with_llm(requirement, existing)
        return self._plan_rule(requirement, existing)

    def _plan_rule(self, requirement: str, existing: List[str]) -> List[SubTask]:
        # 规则：按需求里的文件名/关键词拆；兜底给一个标准三层结构
        tasks: List[SubTask] = []
        keywords = {
            "api": ("src/api.py", "实现 API 接口层"),
            "core": ("src/core.py", "实现核心业务逻辑"),
            "model": ("src/models.py", "实现数据模型"),
            "util": ("src/utils.py", "实现工具函数"),
            "cli": ("src/cli.py", "实现命令行入口"),
            "web": ("src/web.py", "实现 Web 服务"),
            "test": ("tests/test_core.py", "编写单元测试"),
        }
        for kw, (path, instr) in keywords.items():
            if kw in requirement.lower():
                tasks.append(SubTask(path=path, instruction=f"{instr}：{requirement}"))
        if not tasks:
            tasks = [
                SubTask("src/app.py", f"实现主入口：{requirement}"),
                SubTask("src/core.py", f"实现核心逻辑：{requirement}"),
                SubTask("tests/test_core.py", "为上述模块编写单元测试"),
            ]
        return tasks

    def _plan_with_llm(self, requirement: str, existing: List[str]) -> List[SubTask]:
        prompt = (f"请将以下需求拆分为多个模块级子任务，只返回 JSON 数组，"
                  f"元素形如 {{'path':'...','instruction':'...','language':'...'}}：\n"
                  f"{requirement}\n现有文件：{existing}")
        res = self.agent.run(prompt)
        try:
            data = json.loads(res.text)
            return [SubTask.from_dict(d) for d in data]
        except Exception:  # noqa: BLE001
            return self._plan_rule(requirement, existing)
