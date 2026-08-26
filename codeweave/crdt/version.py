"""版本向量与点上下文 —— 追踪操作因果与并发关系。"""
from __future__ import annotations

from typing import Dict, Optional, Set, Tuple

Dot = Tuple[str, int]  # (site_id, counter)


class DotContext:
    """因果上下文：一组已见点的紧凑表示（版本向量）。

    用于判断两个操作是「因果相关」还是「并发」，以及从状态中剔除
    已被下游看到的点(墓碑)时的判定。
    """

    __slots__ = ("_cc",)

    def __init__(self, cc: Optional[Dict[str, int]] = None):
        self._cc: Dict[str, int] = dict(cc or {})

    def dots(self) -> Set[Dot]:
        return {(site, cnt) for site, cnt in self._cc.items() if cnt > 0}

    def next_dot(self, site_id: str) -> Dot:
        cur = self._cc.get(site_id, 0)
        self._cc[site_id] = cur + 1
        return (site_id, cur + 1)

    def max_dot(self, site_id: str) -> int:
        return self._cc.get(site_id, 0)

    def has(self, dot: Dot) -> bool:
        site, cnt = dot
        return cnt <= self._cc.get(site, 0)

    def observe(self, dot: Dot) -> None:
        site, cnt = dot
        if cnt > self._cc.get(site, 0):
            self._cc[site] = cnt

    def join(self, other: "DotContext") -> "DotContext":
        merged = dict(self._cc)
        for site, cnt in other._cc.items():
            merged[site] = max(merged.get(site, 0), cnt)
        return DotContext(merged)

    def as_version_vector(self) -> "VersionVector":
        return VersionVector(self._cc)

    def to_dict(self) -> Dict[str, int]:
        return dict(self._cc)

    @classmethod
    def from_dict(cls, d: dict) -> "DotContext":
        return cls(d)

    def __repr__(self) -> str:
        return f"DotContext({self._cc!r})"

    def __eq__(self, other) -> bool:
        return isinstance(other, DotContext) and self._cc == other._cc


class VersionVector:
    """版本向量：每个副本计数器组成的向量，用于因果比较。"""

    __slots__ = ("_v",)

    def __init__(self, v: Optional[Dict[str, int]] = None):
        self._v: Dict[str, int] = dict(v or {})

    def get(self, site: str) -> int:
        return self._v.get(site, 0)

    def set(self, site: str, cnt: int) -> None:
        self._v[site] = cnt

    def increment(self, site: str) -> int:
        self._v[site] = self._v.get(site, 0) + 1
        return self._v[site]

    def merge(self, other: "VersionVector") -> "VersionVector":
        out = dict(self._v)
        for site, cnt in other._v.items():
            out[site] = max(out.get(site, 0), cnt)
        return VersionVector(out)

    def __le__(self, other: "VersionVector") -> bool:
        for site, cnt in self._v.items():
            if cnt > other._v.get(site, 0):
                return False
        return True

    def __ge__(self, other: "VersionVector") -> bool:
        return other <= self

    def concurrent(self, other: "VersionVector") -> bool:
        return (not self <= other) and (not other <= self)

    def before(self, other: "VersionVector") -> bool:
        return self <= other and self != other

    def __eq__(self, other) -> bool:
        if not isinstance(other, VersionVector):
            return False
        ks = set(self._v) | set(other._v)
        return all(self._v.get(k, 0) == other._v.get(k, 0) for k in ks)

    def to_dict(self) -> Dict[str, int]:
        return dict(self._v)

    @classmethod
    def from_dict(cls, d: dict) -> "VersionVector":
        return cls(d)

    def __repr__(self) -> str:
        return f"VersionVector({self._v!r})"
