"""文本 CRDT —— 面向编辑器的字符级协同文本。

在 RGA 之上提供 insert/delete 操作封装、游标与操作序列化，
可直接用于代码文件的并发编辑。
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from codeweave.crdt.rga import RGA


@dataclass
class TextOp:
    """一条文本操作（幂等、可广播，携带节点身份与锚点保证副本间一致）。"""
    kind: str                      # "insert" | "delete"
    pos: int = 0                   # 可见下标（仅信息用）
    text: str = ""                 # insert 的内容
    length: int = 0                # delete 的长度
    site: str = ""
    seq: int = 0
    ids: list = None               # delete: 被删节点 id 列表 [(site, seq), ...]
    parent: tuple = None           # insert: 锚点节点 id (site, seq)，None=根

    def to_dict(self) -> dict:
        d = {"kind": self.kind, "pos": self.pos, "site": self.site, "seq": self.seq}
        if self.kind == "insert":
            d["text"] = self.text
            d["parent"] = [self.parent[0], self.parent[1]] if self.parent else None
        else:
            d["length"] = self.length
            d["ids"] = [[s, q] for s, q in (self.ids or [])]
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "TextOp":
        p = d.get("parent")
        return cls(
            kind=d["kind"], pos=d.get("pos", 0), text=d.get("text", ""),
            length=d.get("length", 0), site=d.get("site", ""), seq=d.get("seq", 0),
            ids=[tuple(x) for x in d.get("ids", [])],
            parent=(tuple(p) if p else None),
        )


@dataclass
class TextCursor:
    """文本游标：指向某个可见字符位置。"""
    pos: int = 0


class TextDoc:
    """字符级协同文本文档（RGA 封装）。"""

    def __init__(self, site_id: str = "", initial: str = ""):
        self.site_id = site_id
        self._rga = RGA(site_id)
        if initial:
            self.insert(0, initial)

    def insert(self, pos: int, text: str) -> TextOp:
        if not text:
            return TextOp("insert", pos, "", site=self.site_id, seq=0)
        anchor = self._rga._anchor_before_visible_index(pos)
        base = self._rga._clock + 1
        self._rga.insert_text_after(anchor, text, self.site_id, base)
        return TextOp("insert", pos, text=text, site=self.site_id, seq=base,
                      parent=anchor)

    def delete(self, pos: int, length: int) -> TextOp:
        removed = self._rga.delete_range(pos, length)
        return TextOp("delete", pos, length=len(removed), site=self.site_id,
                      seq=self._rga._clock, ids=removed)

    def apply(self, op: TextOp) -> None:
        if op.kind == "insert":
            self._rga.insert_text_after(op.parent, op.text, op.site, op.seq)
        elif op.kind == "delete":
            for nid in (op.ids or []):
                self._rga.remove(nid)
        else:
            raise ValueError(f"unknown op kind: {op.kind}")

    def merge(self, other: "TextDoc") -> "TextDoc":
        out = TextDoc(self.site_id or other.site_id)
        out._rga = self._rga.merge(other._rga)
        return out

    def text(self) -> str:
        return self._rga.to_string()

    def length(self) -> int:
        return self._rga.length()

    def cursor(self, pos: int) -> TextCursor:
        pos = max(0, min(pos, self.length()))
        return TextCursor(pos)

    def to_dict(self) -> dict:
        return {"site": self.site_id, "rga": self._rga.to_dict()}

    @classmethod
    def from_dict(cls, d: dict) -> "TextDoc":
        out = cls(d.get("site", ""))
        out._rga = RGA.from_dict(d.get("rga", {}))
        return out

    def __repr__(self) -> str:
        return f"TextDoc(len={self.length()}, text={self.text()[:40]!r})"

    def __eq__(self, other) -> bool:
        return isinstance(other, TextDoc) and self.text() == other.text()
