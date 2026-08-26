"""智能体编排 —— Provider、规划、并发执行、冗余、并行探索。"""
from codeweave.agents.base import Agent, AgentResult, Role
from codeweave.agents.provider import Provider, OpenAICompatProvider, ProviderRegistry, get_provider
from codeweave.agents.planner import TaskPlanner, SubTask
from codeweave.agents.executor import ConcurrentExecutor
from codeweave.agents.redundant import RedundantAgent
from codeweave.agents.explorer import ParallelExplorer, Branch

__all__ = ["Agent", "AgentResult", "Role", "Provider", "OpenAICompatProvider",
           "ProviderRegistry", "get_provider", "TaskPlanner", "SubTask",
           "ConcurrentExecutor", "RedundantAgent", "ParallelExplorer", "Branch"]
