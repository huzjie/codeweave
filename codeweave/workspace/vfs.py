"""虚拟文件系统 —— 可合并的目录树 + 文件集合。"""
from __future__ import annotations

from typing import Dict, List, Optional

from codeweave.crdt.tree import TreeCrdt
from codeweave.workspace.file import FileCrdt


class VirtualFileSystem:
    """工作区：TreeCrdt 管目录，dict 管文件内容。路径统一规范化（无前导斜杠）。"""

    def __init__(self, site_id: str = ""):
        self.site_id = site_id
        self.tree = TreeCrdt(site_id)
        self._files: Dict[str, FileCrdt] = {}

    @staticmethod
    def _norm(path: str) -> str:
        return path.strip("/")

    # ---- 文件操作 ----
    def create_file(self, path: str, content: str = "") -> FileCrdt:
        key = self._norm(path)
        self.tree.upsert(key, is_dir=False)
        f = FileCrdt(key, self.site_id, content)
        self._files[key] = f
        return f

    def get_file(self, path: str) -> Optional[FileCrdt]:
        return self._files.get(self._norm(path))

    def read(self, path: str) -> Optional[str]:
        f = self._files.get(self._norm(path))
        return f.text() if f else None

    def write(self, path: str, content: str) -> FileCrdt:
        """整体覆写文件内容（删除旧 + 插入新）。"""
        key = self._norm(path)
        f = self._files.get(key)
        if f is None:
            return self.create_file(key, content)
        f.doc.delete(0, f.doc.length())
        f.doc.insert(0, content)
        return f

    def delete_file(self, path: str) -> bool:
        key = self._norm(path)
        if key in self._files:
            del self._files[key]
        return self.tree.remove(key)

    # ---- 目录操作 ----
    def mkdir(self, path: str) -> None:
        self.tree.upsert(self._norm(path), is_dir=True)

    def list_dir(self, path: str = "/") -> List[str]:
        return self.tree.list(self._norm(path))

    def walk(self, path: str = "/") -> List[str]:
        """返回该路径下所有文件路径（规范化，深度优先）。"""
        result = []
        base = self._norm(path)
        for name in self.tree.list(base):
            full = f"{base}/{name}" if base else name
            node = self.tree._resolve(full)
            if node is not None and node.is_dir:
                result.extend(self.walk(full))
            else:
                result.append(full)
        return sorted(result)

    def all_files(self) -> Dict[str, str]:
        """返回 {路径: 内容} 快照。"""
        return {p: self._files[p].text() for p in self._files}

    def is_tombstoned(self, path: str) -> bool:
        """路径是否在树中被删除（墓碑）。"""
        return self.tree.is_tombstoned(self._norm(path))

    def merge(self, other: "VirtualFileSystem") -> "VirtualFileSystem":
        out = VirtualFileSystem(self.site_id or other.site_id)
        out.tree = self.tree.merge(other.tree)
        for path in set(self._files) | set(other._files):
            a = self._files.get(path)
            b = other._files.get(path)
            if a is None:
                out._files[path] = FileCrdt.from_dict(b.to_dict())
            elif b is None:
                out._files[path] = FileCrdt.from_dict(a.to_dict())
            else:
                out._files[path] = a.merge(b)
        return out

    def to_dict(self) -> dict:
        return {
            "site": self.site_id,
            "tree": self.tree.to_dict(),
            "files": {p: f.to_dict() for p, f in self._files.items()},
        }

    @classmethod
    def from_dict(cls, d: dict) -> "VirtualFileSystem":
        out = cls(d.get("site", ""))
        out.tree = TreeCrdt.from_dict(d.get("tree", {}))
        out._files = {p: FileCrdt.from_dict(f) for p, f in d.get("files", {}).items()}
        return out

    def __repr__(self) -> str:
        return f"VirtualFileSystem(files={len(self._files)}, tree_nodes={len(self.tree.list('/'))})"
