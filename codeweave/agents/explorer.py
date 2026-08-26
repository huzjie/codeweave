"""并行探索 —— 多分支并行探索，最后 CRDT 合并。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from codeweave.agents.base import Agent
from codeweave.agents.planner import TaskPlanner, SubTask
from codeweave.agents.executor import ConcurrentExecutor
from codeweave.workspace.vfs import VirtualFileSystem


@dataclass
class Branch:
    """一个探索分支：独立的 VFS 副本。"""
    name: str
    vfs: VirtualFileSystem
    result: dict = field(default_factory=dict)


class ParallelExplorer:
    """多个智能体各自在独立分支上探索，最终合并到主工作区。"""

    def __init__(self, agents: List[Agent], base: VirtualFileSystem):
        self.agents = agents
        self.base = base

    def explore(self, requirement: str, branches: int = 3) -> List[Branch]:
        """创建 branches 个分支并行探索同一需求。"""
        planner = TaskPlanner()
        subtasks = planner.plan(requirement, self.base.walk())
        out: List[Branch] = []
        for i in range(branches):
            vfs = VirtualFileSystem(f"branch-{i}")
            # 复制基础工作区内容
            for path in self.base.walk():
                vfs.write(path, self.base.read(path) or "")
            executor = ConcurrentExecutor(self.agents)
            results = executor.execute(subtasks)
            executor.apply_to(results, vfs)
            out.append(Branch(name=f"branch-{i}", vfs=vfs, result=results))
        return out

    def merge(self, branches: List[Branch]) -> VirtualFileSystem:
        """CRDT 合并所有分支到主工作区。"""
        merged = VirtualFileSystem(self.base.site_id)
        for path in self.base.walk():
            merged.write(path, self.base.read(path) or "")
        for b in branches:
            merged = merged.merge(b.vfs)
        return merged
