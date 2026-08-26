"""冲突解决 —— 策略化裁决合并结果。"""
from __future__ import annotations

from enum import Enum
from typing import Callable, List

from codeweave.workspace.vfs import VirtualFileSystem


class ResolutionStrategy(str, Enum):
    """冲突解决策略。"""
    LAST_WRITER = "last_writer"     # 保留时间戳较新副本
    OURS = "ours"                   # 保留本侧
    THEIRS = "theirs"               # 保留对侧
    CONCAT = "concat"               # 内容拼接（带冲突标记）
    CRDT_MERGE = "crdt_merge"       # 用 CRDT 语义合并（默认，自动收敛）


class ConflictResolver:
    """按策略解决冲突，返回合并后的 VFS。"""

    def __init__(self, strategy: ResolutionStrategy = ResolutionStrategy.CRDT_MERGE):
        self.strategy = strategy

    def resolve(self, ours: VirtualFileSystem, theirs: VirtualFileSystem) -> VirtualFileSystem:
        if self.strategy == ResolutionStrategy.CRDT_MERGE:
            return ours.merge(theirs)
        if self.strategy == ResolutionStrategy.OURS:
            return ours
        if self.strategy == ResolutionStrategy.THEIRS:
            return theirs
        if self.strategy == ResolutionStrategy.LAST_WRITER:
            # 简化：文件数较多者视为「更新」；真实实现应比较版本向量
            return ours if len(ours.walk()) >= len(theirs.walk()) else theirs
        if self.strategy == ResolutionStrategy.CONCAT:
            return self._concat(ours, theirs)
        return ours.merge(theirs)

    def _concat(self, ours: VirtualFileSystem, theirs: VirtualFileSystem) -> VirtualFileSystem:
        out = VirtualFileSystem(ours.site_id)
        for path in set(ours.walk()) | set(theirs.walk()):
            o = ours.read(path)
            t = theirs.read(path)
            if o is not None and t is not None and o != t:
                out.write(path, f"<<<<<<< ours\n{o}\n=======\n{t}\n>>>>>>> theirs\n")
            elif o is not None:
                out.write(path, o)
            else:
                out.write(path, t)
        return out
