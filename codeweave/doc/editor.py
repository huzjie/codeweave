"""编辑器 —— 面向文件的编辑操作封装。"""
from __future__ import annotations

from dataclasses import dataclass

from codeweave.crdt.text import TextDoc


@dataclass
class Edit:
    """一次编辑意图：插入或删除。"""
    kind: str
    pos: int
    text: str = ""
    length: int = 0


class Editor:
    """把一个 TextDoc 包装成易用的编辑器接口。"""

    def __init__(self, doc: TextDoc):
        self.doc = doc

    def insert(self, pos: int, text: str):
        self.doc.insert(pos, text)

    def delete(self, pos: int, length: int):
        self.doc.delete(pos, length)

    def replace(self, pos: int, length: int, text: str):
        self.doc.delete(pos, length)
        self.doc.insert(pos, text)

    def append(self, text: str):
        self.doc.insert(self.doc.length(), text)

    @property
    def text(self) -> str:
        return self.doc.text()
