"""合并审查 —— 合并结果的人工/自动审查门禁。"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from codeweave.workspace.vfs import VirtualFileSystem
from codeweave.conflict.detect import ConflictDetector, Conflict


@dataclass
class MergeReview:
    """一次合并审查的结果。"""
    conflicts: List[Conflict]
    merged: VirtualFileSystem
    approved: bool = False
    notes: str = ""

    @property
    def has_conflicts(self) -> bool:
        return bool(self.conflicts)


def review_merge(ours: VirtualFileSystem, theirs: VirtualFileSystem) -> MergeReview:
    """检测冲突并产出待审查的合并结果。"""
    detector = ConflictDetector()
    conflicts = detector.detect(ours, theirs)
    merged = ours.merge(theirs)
    notes = "发现 %d 处潜在冲突，请人工确认" % len(conflicts) if conflicts else "无冲突，可安全合并"
    return MergeReview(conflicts=conflicts, merged=merged, notes=notes)
