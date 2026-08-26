"""LWW-Register —— 最后写入者胜出的寄存器。"""
from __future__ import annotations

from typing import Any, Generic, Optional, TypeVar

from codeweave.crdt.clock import LamportTimestamp

T = TypeVar("T")


class LWWRegister(Generic[T]):
    """Last-Writer-Wins 寄存器。合并时取时间戳更大者，时间戳相同以 site_id
    字典序确定性裁决，保证全序收敛。"""

    __slots__ = ("value", "ts")

    def __init__(self, value: Optional[T] = None,
                 ts: Optional[LamportTimestamp] = None):
        self.value = value
        self.ts = ts or LamportTimestamp(0, "")

    def assign(self, value: T, ts: LamportTimestamp) -> None:
        if ts >= self.ts:
            self.value = value
            self.ts = ts

    def merge(self, other: "LWWRegister[T]") -> "LWWRegister[T]":
        if other.ts > self.ts:
            return LWWRegister(other.value, other.ts)
        return LWWRegister(self.value, self.ts)

    def __eq__(self, other) -> bool:
        return isinstance(other, LWWRegister) and self.value == other.value \
            and self.ts == other.ts

    def to_dict(self) -> dict:
        return {"v": self.value, "t": self.ts.to_dict()}

    @classmethod
    def from_dict(cls, d: dict) -> "LWWRegister":
        return cls(d.get("v"), LamportTimestamp.from_dict(d.get("t", {"c": 0, "s": ""})))

    def __repr__(self) -> str:
        return f"LWWRegister(value={self.value!r}, ts={self.ts!r})"
