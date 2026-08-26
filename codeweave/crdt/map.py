"""OR-Map —— 可观察移除的映射（键->CRDT 值的容器）。"""
from __future__ import annotations

from typing import Any, Tuple

from codeweave.crdt.version import DotContext


class ORMap:
    """OR-Map：键映射到内嵌 CRDT 值的容器，支持增删改。"""

    __slots__ = ("_site_id", "_context", "_entries")

    def __init__(self, site_id: str = ""):
        self._site_id = site_id
        self._context = DotContext()
        self._entries: dict = {}

    def _next_dot(self):
        return self._context.next_dot(self._site_id)

    def put(self, key: str, value: Any) -> None:
        dot = self._next_dot()
        self._entries.setdefault(key, {})[dot] = value

    def get(self, key: str, default: Any = None) -> Any:
        entry = self._entries.get(key)
        if not entry:
            return default
        vals = [v for v in entry.values() if v is not None]
        if not vals:
            return default
        return vals[-1]

    def remove(self, key: str) -> bool:
        entry = self._entries.get(key)
        if not entry:
            return False
        for dot in list(entry):
            if entry[dot] is not None:
                entry[dot] = None
        return True

    def keys(self):
        return [k for k, e in self._entries.items() if any(v is not None for v in e.values())]

    def items(self):
        return [(k, self.get(k)) for k in self.keys()]

    def merge(self, other: "ORMap") -> "ORMap":
        out = ORMap(self._site_id or other._site_id)
        out._context = self._context.join(other._context)
        for k in set(self._entries) | set(other._entries):
            mine = self._entries.get(k, {})
            theirs = other._entries.get(k, {})
            merged = {}
            for dot in set(mine) | set(theirs):
                if dot in mine and dot in theirs:
                    merged[dot] = _merge_value(mine[dot], theirs[dot])
                else:
                    merged[dot] = mine.get(dot, theirs.get(dot))
            out._entries[k] = merged
        return out

    def to_dict(self) -> dict:
        return {
            "site": self._site_id,
            "ctx": self._context.to_dict(),
            "entries": {
                k: {f"{s}:{c}": v for (s, c), v in dots.items()}
                for k, dots in self._entries.items()
            },
        }

    @classmethod
    def from_dict(cls, d: dict) -> "ORMap":
        out = cls(d.get("site", ""))
        out._context = DotContext.from_dict(d.get("ctx", {}))
        for k, dots in d.get("entries", {}).items():
            entry = {}
            for kk, v in dots.items():
                site, _, seq = kk.partition(":")
                entry[(site, int(seq))] = v
            out._entries[k] = entry
        return out

    def __repr__(self) -> str:
        return f"ORMap(keys={self.keys()!r})"


def _merge_value(a: Any, b: Any) -> Any:
    if a is None:
        return b
    if b is None:
        return a
    if hasattr(a, "merge") and type(a) is type(b):
        try:
            return a.merge(b)
        except Exception:
            pass
    return b
