"""工作区同步 —— 把 VFS 变更封装成可广播操作，并在对端应用。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from codeweave.workspace.vfs import VirtualFileSystem


@dataclass
class WorkspaceOp:
    """一条工作区级操作。"""
    kind: str                 # create_file / write_file / delete_file / mkdir
    path: str = ""
    content: str = ""
    file_op: Optional[dict] = None   # 文件内文本操作（to_dict 后的 TextOp）

    def to_dict(self) -> dict:
        return {"kind": self.kind, "path": self.path, "content": self.content,
                "file_op": self.file_op}

    @classmethod
    def from_dict(cls, d: dict) -> "WorkspaceOp":
        return cls(kind=d["kind"], path=d.get("path", ""), content=d.get("content", ""),
                   file_op=d.get("file_op"))


class WorkspaceSync:
    """把 VFS 的操作广播/应用封装起来。"""

    def __init__(self, vfs: VirtualFileSystem):
        self.vfs = vfs

    def create_file(self, path: str, content: str = "") -> WorkspaceOp:
        self.vfs.create_file(path, content)
        return WorkspaceOp("create_file", path=path, content=content)

    def write_file(self, path: str, content: str) -> WorkspaceOp:
        self.vfs.write(path, content)
        return WorkspaceOp("write_file", path=path, content=content)

    def delete_file(self, path: str) -> WorkspaceOp:
        self.vfs.delete_file(path)
        return WorkspaceOp("delete_file", path=path)

    def mkdir(self, path: str) -> WorkspaceOp:
        self.vfs.mkdir(path)
        return WorkspaceOp("mkdir", path=path)

    def apply(self, op: WorkspaceOp) -> None:
        if op.kind == "create_file":
            self.vfs.create_file(op.path, op.content)
        elif op.kind == "write_file":
            self.vfs.write(op.path, op.content)
        elif op.kind == "delete_file":
            self.vfs.delete_file(op.path)
        elif op.kind == "mkdir":
            self.vfs.mkdir(op.path)
        else:
            raise ValueError(f"unknown workspace op: {op.kind}")
