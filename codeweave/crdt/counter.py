"""计数器 CRDT —— 只增计数器与正负计数器。"""
from __future__ import annotations

from typing import Dict


class GCounter:
    """G-Counter（只增计数器）：每个副本独立计数，合并取逐站点最大值。"""

    __slots__ = ("_counts",)

    def __init__(self, counts: Dict[str, int] = None):
        self._counts: Dict[str, int] = dict(counts or {})

    def increment(self, site_id: str, amount: int = 1) -> None:
        self._counts[site_id] = self._counts.get(site_id, 0) + amount

    def value(self) -> int:
        return sum(self._counts.values())

    def merge(self, other: "GCounter") -> "GCounter":
        out = dict(self._counts)
        for site, cnt in other._counts.items():
            out[site] = max(out.get(site, 0), cnt)
        return GCounter(out)

    def to_dict(self) -> Dict[str, int]:
        return dict(self._counts)

    @classmethod
    def from_dict(cls, d: dict) -> "GCounter":
        return cls(d)

    def __repr__(self) -> str:
        return f"GCounter(value={self.value()})"


class PNCounter:
    """PN-Counter（正负计数器）：两个 G-Counter 之差，支持加减。"""

    __slots__ = ("inc", "dec")

    def __init__(self, inc: GCounter = None, dec: GCounter = None):
        self.inc = inc or GCounter()
        self.dec = dec or GCounter()

    def increment(self, site_id: str, amount: int = 1) -> None:
        self.inc.increment(site_id, amount)

    def decrement(self, site_id: str, amount: int = 1) -> None:
        self.dec.increment(site_id, amount)

    def value(self) -> int:
        return self.inc.value() - self.dec.value()

    def merge(self, other: "PNCounter") -> "PNCounter":
        return PNCounter(self.inc.merge(other.inc), self.dec.merge(other.dec))

    def to_dict(self) -> dict:
        return {"inc": self.inc.to_dict(), "dec": self.dec.to_dict()}

    @classmethod
    def from_dict(cls, d: dict) -> "PNCounter":
        return cls(GCounter.from_dict(d.get("inc", {})), GCounter.from_dict(d.get("dec", {})))

    def __repr__(self) -> str:
        return f"PNCounter(value={self.value()})"
