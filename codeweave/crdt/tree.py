"""树形 CRDT —— 用于工作区目录层次的无冲突合并。"""
from __future__ import annotations

from typing import Dict, List, Optional

from codeweave.crdt.clock import LamportTimestamp
from codeweave.crdt.version import DotContext


class TreeNode:
    __slots__ = ("path", "is_dir", "ts", "deleted", "children")

    def __init__(self, path: str, is_dir: bool, ts: LamportTimestamp, deleted: bool = False):
        self.path = path
        self.is_dir = is_dir
        self.ts = ts
        self.deleted = deleted
        self.children: Dict[str, "TreeNode"] = {}


class TreeCrdt:
    """目录树 CRDT：节点按路径定位，删除用墓碑，合并取时间戳裁决。"""

    def __init__(self, site_id: str = ""):
        self.site_id = site_id
        self._clock = 0
        self._context = DotContext()
        self._root = TreeNode("/", True, LamportTimestamp(0, "root"))

    def _tick(self) -> LamportTimestamp:
        self._clock += 1
        return LamportTimestamp(self._clock, self.site_id)

    def _resolve(self, path: str, create: bool = False) -> Optional[TreeNode]:
        if path in ("", "/"):
            return self._root
        parts = [p for p in path.strip("/").split("/") if p]
        cur = self._root
        acc = ""
        for p in parts:
            acc = acc + "/" + p
            nxt = cur.children.get(p)
            if nxt is None:
                if create:
                    nxt = TreeNode(acc, True, self._tick())  # 中间节点必为目录
                    cur.children[p] = nxt
                else:
                    return None
            cur = nxt
        return cur

    def upsert(self, path: str, is_dir: bool) -> None:
        parts = [p for p in path.strip("/").split("/") if p]
        parent_path = "/" + "/".join(parts[:-1])
        parent = self._resolve(parent_path, create=True)
        name = parts[-1]
        node = parent.children.get(name)
        if node is None:
            parent.children[name] = TreeNode(path, is_dir, self._tick())
        else:
            node.ts = self._tick()
            node.is_dir = is_dir
            node.deleted = False

    def remove(self, path: str) -> bool:
        node = self._resolve(path)
        if node is None:
            return False
        node.deleted = True
        return True

    def list(self, path: str = "/") -> List[str]:
        node = self._resolve(path)
        if node is None:
            return []
        return sorted([c for c, n in node.children.items() if not n.deleted])

    def contains(self, path: str) -> bool:
        node = self._resolve(path)
        return node is not None and not node.deleted

    def is_tombstoned(self, path: str) -> bool:
        """节点存在且被删除（墓碑）。"""
        node = self._resolve(path)
        return node is not None and node.deleted

    def merge(self, other: "TreeCrdt") -> "TreeCrdt":
        out = TreeCrdt(self.site_id or other.site_id)
        out._clock = max(self._clock, other._clock)
        out._context = self._context.join(other._context)
        out._root = _merge_node(self._root, other._root)
        return out

    def to_dict(self) -> dict:
        return {"site": self.site_id, "clock": self._clock,
                "ctx": self._context.to_dict(), "root": _node_to_dict(self._root)}

    @classmethod
    def from_dict(cls, d: dict) -> "TreeCrdt":
        out = cls(d.get("site", ""))
        out._clock = d.get("clock", 0)
        out._context = DotContext.from_dict(d.get("ctx", {}))
        out._root = _node_from_dict(d.get("root", {}))
        return out


def _node_to_dict(n: TreeNode) -> dict:
    return {
        "path": n.path, "dir": n.is_dir, "d": n.deleted, "t": n.ts.to_dict(),
        "children": {k: _node_to_dict(v) for k, v in n.children.items()},
    }


def _node_from_dict(d: dict) -> TreeNode:
    n = TreeNode(d.get("path", "/"), d.get("dir", True),
                 LamportTimestamp.from_dict(d.get("t", {"c": 0, "s": ""})), d.get("d", False))
    for k, v in d.get("children", {}).items():
        n.children[k] = _node_from_dict(v)
    return n


def _merge_node(a: TreeNode, b: TreeNode) -> TreeNode:
    """合并两棵子树：children 始终并集递归合并；节点自身元数据按时间戳裁决。"""
    out = _node_from_dict(_node_to_dict(a))
    if b.ts > a.ts:
        out.is_dir = b.is_dir
        out.ts = b.ts
        out.deleted = b.deleted
        out.path = b.path
    elif b.ts == a.ts:
        out.deleted = a.deleted and b.deleted
        out.is_dir = a.is_dir or b.is_dir
    for name, child in b.children.items():
        if name not in out.children:
            out.children[name] = _node_from_dict(_node_to_dict(child))
        else:
            out.children[name] = _merge_node(out.children[name], child)
    return out
