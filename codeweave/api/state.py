"""API 共享状态 —— 进程内单例工作区与会话。"""
from __future__ import annotations

import threading
from typing import Dict

from codeweave.workspace.vfs import VirtualFileSystem


class ServerState:
    """控制面共享状态：一个主工作区 + 会话锁。"""

    def __init__(self, site_id: str = "server"):
        self.vfs = VirtualFileSystem(site_id)
        self.site_id = site_id
        self.lock = threading.RLock()
        self.sessions: Dict[str, dict] = {}
        self._seq = 0

    def next_seq(self) -> int:
        self._seq += 1
        return self._seq


DEFAULT_STATE = ServerState()


def get_state() -> ServerState:
    return DEFAULT_STATE
