"""diff/patch —— 基于 LCS 的行级差异算法（零依赖）。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class PatchHunk:
    """一个 diff 块。"""
    old_start: int = 0
    old_lines: int = 0
    new_start: int = 0
    new_lines: int = 0
    lines: List[str] = field(default_factory=list)   # 带 +/-/空格前缀


@dataclass
class Patch:
    """一组 diff 块，支持应用到文本。"""
    hunks: List[PatchHunk] = field(default_factory=list)


def _lcs_table(a: List[str], b: List[str]) -> List[List[int]]:
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            dp[i][j] = dp[i + 1][j + 1] + 1 if a[i] == b[j] else max(dp[i + 1][j], dp[i][j + 1])
    return dp


def _diff_ops(a: List[str], b: List[str]):
    """返回 op 序列：('equal', i, j) / ('delete', i) / ('insert', j)。"""
    dp = _lcs_table(a, b)
    ops = []
    i = j = 0
    n, m = len(a), len(b)
    while i < n and j < m:
        if a[i] == b[j]:
            ops.append(("equal", i, j))
            i += 1
            j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            ops.append(("delete", i, None))
            i += 1
        else:
            ops.append(("insert", None, j))
            j += 1
    while i < n:
        ops.append(("delete", i, None))
        i += 1
    while j < m:
        ops.append(("insert", None, j))
        j += 1
    return ops


class LineDiff:
    """行级 diff 计算器。"""

    def __init__(self, old_text: str, new_text: str):
        self.old_lines = old_text.splitlines(keepends=True)
        self.new_lines = new_text.splitlines(keepends=True)

    def unified(self, context: int = 3) -> str:
        """生成 unified diff 文本。"""
        ops = _diff_ops(self.old_lines, self.new_lines)
        out = []
        old_i = new_i = 0
        for op in ops:
            if op[0] == "equal":
                old_i += 1
                new_i += 1
            elif op[0] == "delete":
                out.append(f"-{self.old_lines[op[1]]}")
                old_i += 1
            else:
                out.append(f"+{self.new_lines[op[2]]}")
                new_i += 1
        return "".join(out)

    def hunks(self) -> List[PatchHunk]:
        """按块分组（相邻 +/- 合并，中间 equal 作为上下文）。"""
        ops = _diff_ops(self.old_lines, self.new_lines)
        hunks: List[PatchHunk] = []
        cur: List[str] = []
        cur_old = cur_new = 0
        old_idx = new_idx = 0

        def flush():
            nonlocal cur, cur_old, cur_new
            if cur:
                hunks.append(PatchHunk(old_start=cur_old, new_start=cur_new, lines=cur))
                cur = []
                cur_old = cur_new = 0

        for op in ops:
            if op[0] == "equal":
                flush()
                old_idx += 1
                new_idx += 1
            elif op[0] == "delete":
                if not cur:
                    cur_old = old_idx
                    cur_new = new_idx
                cur.append("-" + self.old_lines[op[1]])
                old_idx += 1
            else:
                if not cur:
                    cur_old = old_idx
                    cur_new = new_idx
                cur.append("+" + self.new_lines[op[2]])
                new_idx += 1
        flush()
        for h in hunks:
            h.old_lines = sum(1 for l in h.lines if l.startswith("-"))
            h.new_lines = sum(1 for l in h.lines if l.startswith("+"))
        return hunks

    def to_patch(self) -> Patch:
        return Patch(hunks=self.hunks())


def diff_lines(old_text: str, new_text: str) -> Patch:
    return LineDiff(old_text, new_text).to_patch()


def apply_patch(old_text: str, patch: Patch) -> str:
    """将 patch 应用到旧文本，返回新文本。"""
    lines = old_text.splitlines(keepends=True)
    for hunk in patch.hunks:
        replace: List[str] = []
        for l in hunk.lines:
            if l.startswith("+"):
                replace.append(l[1:])
            elif l.startswith("-"):
                pass
            else:
                replace.append(l[1:])
        start = hunk.old_start
        end = hunk.old_start + hunk.old_lines
        lines = lines[:start] + replace + lines[end:]
    return "".join(lines)
