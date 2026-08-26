"""逻辑时钟 —— Lamport 时钟与混合逻辑时钟(HLC)。

为并发操作提供可比较的时间戳，是 CRDT 中给操作排序、判定并发的基础。
"""
from __future__ import annotations

import time
from typing import NamedTuple


class LamportClock:
    """Lamport 逻辑时钟。

    每条消息/操作携带 (counter, site_id)；收到消息时
    counter = max(local, remote) + 1，保证因果序单调不减。
    """

    __slots__ = ("counter", "site_id")

    def __init__(self, site_id: str, counter: int = 0):
        self.site_id = site_id
        self.counter = counter

    def tick(self) -> int:
        self.counter += 1
        return self.counter

    def observe(self, remote_counter: int) -> int:
        self.counter = max(self.counter, remote_counter) + 1
        return self.counter

    def timestamp(self) -> "LamportTimestamp":
        return LamportTimestamp(self.counter, self.site_id)

    def __repr__(self) -> str:
        return f"LamportClock(counter={self.counter}, site={self.site_id!r})"


class LamportTimestamp(NamedTuple):
    """不可变的 Lamport 时间戳，可比较。"""
    counter: int
    site_id: str

    def __lt__(self, other: "LamportTimestamp") -> bool:
        return (self.counter, self.site_id) < (other.counter, other.site_id)

    def __le__(self, other: "LamportTimestamp") -> bool:
        return (self.counter, self.site_id) <= (other.counter, other.site_id)

    def to_dict(self) -> dict:
        return {"c": self.counter, "s": self.site_id}

    @classmethod
    def from_dict(cls, d: dict) -> "LamportTimestamp":
        return cls(d["c"], d["s"])


class HybridLogicalClock:
    """混合逻辑时钟(HLC)：物理时间 + 逻辑计数，兼顾因果与墙钟序。"""

    __slots__ = ("physical_ms", "logical", "site_id", "_last_ms")

    def __init__(self, site_id: str):
        self.site_id = site_id
        self._last_ms = 0
        self.physical_ms = 0
        self.logical = 0

    def now(self) -> "HLCTimestamp":
        ms = int(time.time() * 1000)
        if ms > self._last_ms:
            self._last_ms = ms
            self.logical = 0
        else:
            self.logical += 1
        self.physical_ms = self._last_ms
        return HLCTimestamp(self._last_ms, self.logical, self.site_id)

    def observe(self, remote: "HLCTimestamp") -> "HLCTimestamp":
        ms = int(time.time() * 1000)
        self._last_ms = max(ms, self._last_ms, remote.physical_ms)
        if self._last_ms == remote.physical_ms and remote.logical >= self.logical:
            self.logical = remote.logical + 1
        elif self._last_ms > remote.physical_ms:
            self.logical += 1
        else:
            self.logical = 0
        self.physical_ms = self._last_ms
        return HLCTimestamp(self._last_ms, self.logical, self.site_id)

    def __repr__(self) -> str:
        return f"HybridLogicalClock(site={self.site_id!r})"


class HLCTimestamp(NamedTuple):
    """HLC 时间戳，可比。"""
    physical_ms: int
    logical: int
    site_id: str

    def __lt__(self, other: "HLCTimestamp") -> bool:
        return (self.physical_ms, self.logical, self.site_id) < \
            (other.physical_ms, other.logical, other.site_id)

    def to_dict(self) -> dict:
        return {"p": self.physical_ms, "l": self.logical, "s": self.site_id}

    @classmethod
    def from_dict(cls, d: dict) -> "HLCTimestamp":
        return cls(d["p"], d["l"], d["s"])
