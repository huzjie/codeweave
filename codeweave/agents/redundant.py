"""冗余智能体 —— 同一任务多个 Agent 产出，投票/择优合并。"""
from __future__ import annotations

from typing import Callable, List, Optional

from codeweave.agents.base import Agent, AgentResult


class RedundantAgent:
    """对同一任务运行 N 个智能体，按评分选择最佳输出（冗余鲁棒性）。"""

    def __init__(self, agents: List[Agent],
                 scorer: Optional[Callable[[str], float]] = None):
        self.agents = agents
        self.scorer = scorer or default_scorer

    def run(self, task: str, system: Optional[str] = None) -> AgentResult:
        outputs = [a.run(task, system=system) for a in self.agents]
        ok = [r for r in outputs if r.ok]
        if not ok:
            return AgentResult(ok=False, error="; ".join(r.error for r in outputs))
        best = max(ok, key=lambda r: self.scorer(r.text))
        best.meta = {"candidates": len(outputs), "votes": len(ok)}
        return best


def default_scorer(text: str) -> float:
    """默认评分：完整性（长度）+ 结构特征（含函数/类定义）。"""
    score = min(len(text) / 200.0, 5.0)
    score += text.count("def ") * 0.5
    score += text.count("class ") * 1.0
    score += text.count("import ") * 0.3
    return score
