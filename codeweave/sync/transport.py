"""传输抽象 —— 消息的发送/接收接口。"""
from __future__ import annotations

from typing import Callable, List, Optional

from codeweave.sync.protocol import SyncMessage


class Transport:
    """传输层基类：send 发送，on_message 注册回调。"""

    def send(self, msg: SyncMessage) -> None:
        raise NotImplementedError

    def on_message(self, handler: Callable[[SyncMessage], None]) -> None:
        raise NotImplementedError

    def start(self) -> None:
        pass

    def close(self) -> None:
        pass


class InMemoryTransport(Transport):
    """进程内传输：适合单机多智能体演示与测试。"""

    def __init__(self):
        self._handlers: List[Callable[[SyncMessage], None]] = []
        self._peers: List["InMemoryTransport"] = []

    def connect(self, peer: "InMemoryTransport") -> None:
        self._peers.append(peer)

    def send(self, msg: SyncMessage) -> None:
        for peer in self._peers:
            for h in peer._handlers:
                h(msg)

    def on_message(self, handler: Callable[[SyncMessage], None]) -> None:
        self._handlers.append(handler)
