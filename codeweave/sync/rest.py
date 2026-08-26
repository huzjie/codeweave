"""REST 传输 —— 用 urllib 做 HTTP 同步（零依赖）。"""
from __future__ import annotations

import json
import urllib.request
from typing import Callable, List, Optional

from codeweave.sync.protocol import SyncMessage
from codeweave.sync.transport import Transport


class RestTransport(Transport):
    """把消息 POST 到远端 /api/sync/apply。"""

    def __init__(self, base_url: str, token: str = "", timeout: int = 30):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self._handlers: List[Callable[[SyncMessage], None]] = []

    def send(self, msg: SyncMessage) -> None:
        url = self.base_url + "/api/sync/apply"
        data = json.dumps(msg.to_dict()).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        req = urllib.request.Request(url, data=data, method="POST", headers=headers)
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310
            resp.read()

    def on_message(self, handler: Callable[[SyncMessage], None]) -> None:
        self._handlers.append(handler)
