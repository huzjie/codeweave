"""WebSocket 传输 —— 可选的实时双向同步（需 websocket 客户端库）。"""
from __future__ import annotations

from typing import Callable, List, Optional

from codeweave.sync.protocol import SyncMessage
from codeweave.sync.transport import Transport


class WebSocketTransport(Transport):
    """WebSocket 传输骨架。

    需要第三方 websocket 库（如 websocket-client）时使用；未安装则
    在 start 时抛错提示。这里仅提供接口骨架，保证核心零依赖。
    """

    def __init__(self, url: str):
        self.url = url
        self._handlers: List[Callable[[SyncMessage], None]] = []
        self._ws = None

    def send(self, msg: SyncMessage) -> None:
        if self._ws is None:
            raise RuntimeError("WebSocket 未连接，请先 start()")
        self._ws.send(msg.to_dict())

    def on_message(self, handler: Callable[[SyncMessage], None]) -> None:
        self._handlers.append(handler)

    def start(self) -> None:
        try:
            import websocket  # type: ignore
        except ImportError as e:  # noqa: BLE001
            raise RuntimeError("需要安装 websocket-client：pip install websocket-client") from e
        self._ws = websocket.WebSocket()
        self._ws.connect(self.url)

    def close(self) -> None:
        if self._ws is not None:
            self._ws.close()
