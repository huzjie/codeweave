"""序列化 —— CRDT 状态与 JSON 互转。"""
from __future__ import annotations

import json
from typing import Any


def to_json(obj: Any) -> str:
    """将任意可序列化 CRDT 状态编码为 JSON 字符串。"""
    if hasattr(obj, "to_dict"):
        return json.dumps(obj.to_dict(), ensure_ascii=False)
    return json.dumps(obj, ensure_ascii=False, default=str)


def from_json(raw: str, cls=None):
    """将 JSON 字符串解码为对象；给定 cls 时调用 cls.from_dict。"""
    d = json.loads(raw)
    if cls is not None:
        return cls.from_dict(d)
    return d
