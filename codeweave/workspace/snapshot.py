"""快照 —— 工作区的可持久化状态点。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict

from codeweave.workspace.vfs import VirtualFileSystem


@dataclass
class Snapshot:
    """工作区在某个时间点的完整状态。"""
    files: Dict[str, str] = field(default_factory=dict)   # 路径 -> 内容
    meta: Dict[str, dict] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {"files": self.files, "meta": self.meta}

    @classmethod
    def from_dict(cls, d: dict) -> "Snapshot":
        return cls(files=dict(d.get("files", {})), meta=dict(d.get("meta", {})))


def snapshot_of(vfs: VirtualFileSystem) -> Snapshot:
    """从 VFS 生成快照。"""
    snap = Snapshot()
    for path in vfs.walk():
        f = vfs.get_file(path)
        if f is not None:
            snap.files[path] = f.text()
    return snap


def restore_snapshot(vfs: VirtualFileSystem, snap: Snapshot) -> None:
    """将快照恢复到 VFS（整体覆写）。"""
    for path, content in snap.files.items():
        vfs.write(path, content)
