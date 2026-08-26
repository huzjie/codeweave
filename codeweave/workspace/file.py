"""文件 CRDT —— 路径 + 文本 CRDT + 元数据。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from codeweave.crdt.register import LWWRegister
from codeweave.crdt.clock import LamportTimestamp
from codeweave.crdt.text import TextDoc, TextOp


@dataclass
class FileMeta:
    """文件元数据（LWW 语义）。"""
    language: str = ""
    owner: str = ""


class FileCrdt:
    """一个代码文件的 CRDT 表示：文本 + 元数据。"""

    def __init__(self, path: str, site_id: str = "", initial: str = ""):
        self.path = path
        self.doc = TextDoc(site_id, initial)
        self.meta: LWWRegister = LWWRegister()

    def set_meta(self, language: str, owner: str, ts: LamportTimestamp) -> None:
        self.meta.assign(FileMeta(language=language, owner=owner), ts)

    def insert(self, pos: int, text: str) -> TextOp:
        return self.doc.insert(pos, text)

    def delete(self, pos: int, length: int) -> TextOp:
        return self.doc.delete(pos, length)

    def apply(self, op: TextOp) -> None:
        self.doc.apply(op)

    def text(self) -> str:
        return self.doc.text()

    def merge(self, other: "FileCrdt") -> "FileCrdt":
        out = FileCrdt(self.path, self.doc.site_id or other.doc.site_id)
        out.doc = self.doc.merge(other.doc)
        out.meta = self.meta.merge(other.meta)
        return out

    def to_dict(self) -> dict:
        return {"path": self.path, "doc": self.doc.to_dict(), "meta": self.meta.to_dict()}

    @classmethod
    def from_dict(cls, d: dict) -> "FileCrdt":
        out = cls(d.get("path", ""))
        out.doc = TextDoc.from_dict(d.get("doc", {}))
        out.meta = LWWRegister.from_dict(d.get("meta", {"v": None, "t": {"c": 0, "s": ""}}))
        return out

    def __repr__(self) -> str:
        return f"FileCrdt(path={self.path!r}, len={self.doc.length()})"
