"""同步协议 —— 节点间广播的消息封装。"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class MessageType(str, Enum):
    OP = "op"                 # 文本/工作区操作
    STATE = "state"           # 完整状态同步
    SNAPSHOT = "snapshot"     # 快照
    ACK = "ack"


@dataclass
class SyncMessage:
    """一条同步消息，可在任意传输上广播。"""
    type: MessageType
    site_id: str = ""
    seq: int = 0
    payload: Any = None
    meta: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {"type": self.type.value, "site_id": self.site_id, "seq": self.seq,
                "payload": self.payload, "meta": self.meta}

    @classmethod
    def from_dict(cls, d: dict) -> "SyncMessage":
        return cls(type=MessageType(d["type"]), site_id=d.get("site_id", ""),
                   seq=d.get("seq", 0), payload=d.get("payload"),
                   meta=d.get("meta", {}))
