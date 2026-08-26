"""工作区 —— 虚拟文件系统 + 文件 CRDT + 快照/同步。"""
from codeweave.workspace.file import FileCrdt, FileMeta
from codeweave.workspace.vfs import VirtualFileSystem
from codeweave.workspace.snapshot import Snapshot, snapshot_of, restore_snapshot
from codeweave.workspace.sync import WorkspaceSync, WorkspaceOp

__all__ = ["FileCrdt", "FileMeta", "VirtualFileSystem", "Snapshot",
           "snapshot_of", "restore_snapshot", "WorkspaceSync", "WorkspaceOp"]
