"""游标 —— 协同编辑中的位置追踪。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Cursor:
    """指向文本中的位置（行, 列），支持随插入/删除调整。"""
    line: int = 0
    col: int = 0

    def clamp(self, lines: list) -> "Cursor":
        line = max(0, min(self.line, len(lines) - 1 if lines else 0))
        col = max(0, min(self.col, len(lines[line]) if lines else 0))
        return Cursor(line, col)

    def __repr__(self) -> str:
        return f"Cursor({self.line}:{self.col})"
