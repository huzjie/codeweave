"""冲突检测 —— 识别并发编辑中的冲突。"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List

from codeweave.workspace.vfs import VirtualFileSystem


class ConflictKind(str, Enum):
    SAME_FILE = "same_file"          # 两个副本改了同一文件
    DELETE_EDIT = "delete_edit"      # 一方删除、一方编辑
    FILE_VS_DIR = "file_vs_dir"      # 同名文件/目录冲突
    META = "meta"                    # 元数据冲突


@dataclass
class Conflict:
    path: str
    kind: ConflictKind
    detail: str = ""


class ConflictDetector:
    """比较两个 VFS 快照，找出潜在冲突。"""

    def detect(self, a: VirtualFileSystem, b: VirtualFileSystem) -> List[Conflict]:
        conflicts: List[Conflict] = []
        a_files = set(a.walk())
        b_files = set(b.walk())

        # 双方都有的文件：内容是否不同（说明发生了并发编辑）
        for path in a_files & b_files:
            if a.read(path) != b.read(path):
                conflicts.append(Conflict(path, ConflictKind.SAME_FILE,
                                          "并发编辑产生不同内容"))
        # 一方存在、另一方树中该路径为墓碑（被删除）
        for path in a_files - b_files:
            if b.is_tombstoned(path):
                conflicts.append(Conflict(path, ConflictKind.DELETE_EDIT,
                                          "文件在一侧被删除"))
        for path in b_files - a_files:
            if a.is_tombstoned(path):
                conflicts.append(Conflict(path, ConflictKind.DELETE_EDIT,
                                          "文件在一侧被删除"))
        return conflicts
