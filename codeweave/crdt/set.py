"""集合 CRDT —— G-Set / 2P-Set / OR-Set。"""
from __future__ import annotations

from typing import Any, Iterable, Set


class GSet:
    """G-Set：只增集合，合并即并集。"""

    __slots__ = ("_s",)

    def __init__(self, values: Iterable[Any] = None):
        self._s: Set[Any] = set(values or ())

    def add(self, value: Any) -> None:
        self._s.add(value)

    def values(self) -> Set[Any]:
        return set(self._s)

    def merge(self, other: "GSet") -> "GSet":
        return GSet(self._s | other._s)

    def to_dict(self) -> dict:
        return {"v": sorted(map(str, self._s))}

    @classmethod
    def from_dict(cls, d: dict) -> "GSet":
        return cls(d.get("v", []))

    def __repr__(self) -> str:
        return f"GSet({self._s!r})"


class TwoPhaseSet:
    """2P-Set：G-Set + 墓碑集合，支持删除但不可重加。"""

    __slots__ = ("added", "removed")

    def __init__(self, added: Iterable[Any] = None, removed: Iterable[Any] = None):
        self.added: Set[Any] = set(added or ())
        self.removed: Set[Any] = set(removed or ())

    def add(self, value: Any) -> None:
        self.added.add(value)

    def remove(self, value: Any) -> None:
        if value in self.added:
            self.removed.add(value)

    def values(self) -> Set[Any]:
        return self.added - self.removed

    def merge(self, other: "TwoPhaseSet") -> "TwoPhaseSet":
        return TwoPhaseSet(self.added | other.added, self.removed | other.removed)

    def to_dict(self) -> dict:
        return {"a": sorted(map(str, self.added)), "r": sorted(map(str, self.removed))}

    @classmethod
    def from_dict(cls, d: dict) -> "TwoPhaseSet":
        return cls(d.get("a", []), d.get("r", []))

    def __repr__(self) -> str:
        return f"TwoPhaseSet({self.values()!r})"


class ORSet:
    """OR-Set：可加可删的可观察移除集合，支持删除后重加。"""

    __slots__ = ("_elems", "_context", "_site_id")

    def __init__(self, site_id: str = ""):
        from codeweave.crdt.version import DotContext
        self._elems: dict = {}       # value -> {dot: present_bool}
        self._context = DotContext()
        self._site_id = site_id

    def _next_dot(self):
        return self._context.next_dot(self._site_id)

    def add(self, value: Any) -> None:
        dot = self._next_dot()
        self._elems.setdefault(value, {})[dot] = True

    def remove(self, value: Any) -> bool:
        tags = self._elems.get(value)
        if not tags:
            return False
        for dot in list(tags):
            if tags[dot]:
                tags[dot] = False
        return True

    def values(self) -> Set[Any]:
        return {v for v, tags in self._elems.items() if any(tags.values())}

    def merge(self, other: "ORSet") -> "ORSet":
        out = ORSet(self._site_id or other._site_id)
        out._context = self._context.join(other._context)
        for v in set(self._elems) | set(other._elems):
            mine = self._elems.get(v, {})
            theirs = other._elems.get(v, {})
            merged = {}
            for dot in set(mine) | set(theirs):
                merged[dot] = mine.get(dot, False) or theirs.get(dot, False)
            out._elems[v] = merged
        return out

    def to_dict(self) -> dict:
        return {
            "site": self._site_id,
            "ctx": self._context.to_dict(),
            "elems": {
                str(v): {f"{s}:{c}": p for (s, c), p in tags.items()}
                for v, tags in self._elems.items()
            },
        }

    @classmethod
    def from_dict(cls, d: dict) -> "ORSet":
        from codeweave.crdt.version import DotContext
        out = cls(d.get("site", ""))
        out._context = DotContext.from_dict(d.get("ctx", {}))
        for vs, tags in d.get("elems", {}).items():
            entry = {}
            for k, p in tags.items():
                site, _, seq = k.partition(":")
                entry[(site, int(seq))] = p
            out._elems[vs] = entry
        return out

    def __repr__(self) -> str:
        return f"ORSet({self.values()!r})"
