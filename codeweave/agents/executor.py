"""并发执行器 —— 多智能体并行处理子任务。"""
from __future__ import annotations

import threading
from dataclasses import dataclass, field
from typing import Dict, List

from codeweave.agents.base import Agent
from codeweave.agents.planner import SubTask


@dataclass
class TaskResult:
    subtask: SubTask
    output: str = ""
    ok: bool = True
    error: str = ""


class ConcurrentExecutor:
    """用线程池并行调度多个 Agent 执行子任务。"""

    def __init__(self, agents: List[Agent], max_workers: int = 4):
        self.agents = agents
        self.max_workers = max_workers

    def execute(self, subtasks: List[SubTask]) -> Dict[str, TaskResult]:
        """并行执行子任务，返回 {path: TaskResult}。"""
        results: Dict[str, TaskResult] = {}
        lock = threading.Lock()
        sem = threading.Semaphore(self.max_workers)

        def _run(st: SubTask, agent: Agent):
            sem.acquire()
            try:
                prompt = f"@file:{st.path}\n{st.instruction}"
                res = agent.run(prompt)
                with lock:
                    results[st.path] = TaskResult(st, res.text, res.ok, res.error)
            finally:
                sem.release()

        threads = []
        for i, st in enumerate(subtasks):
            agent = self.agents[i % len(self.agents)]
            t = threading.Thread(target=_run, args=(st, agent))
            t.start()
            threads.append(t)
        for t in threads:
            t.join()
        return results

    def apply_to(self, results: Dict[str, TaskResult], vfs) -> None:
        """把执行结果写入 VFS。"""
        from codeweave.workspace.vfs import VirtualFileSystem
        for path, r in results.items():
            if r.ok:
                vfs.write(path, r.output)
