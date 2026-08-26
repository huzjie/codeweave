"""RGA —— 复制的可增长数组（树形序列 CRDT）。

采用「树形 RGA」设计：每个元素记录其插入锚点(parent)，children 为
直接插在该元素之后的元素集合。遍历时 children 按 (时间戳, site, seq)
降序排序做深度优先展开，得到确定性的线性化顺序——并发插入天然收敛。

删除用墓碑（不删结构），保证并发插入不被误删。
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from codeweave.crdt.clock import LamportTimestamp
from codeweave.crdt.version import DotContext

NodeId = Tuple[str, int]
ROOT_ID: NodeId = ("__root__", 0)


class _Node:
    __slots__ = ("id", "ts", "value", "deleted", "children")

    def __init__(self, nid: NodeId, ts: LamportTimestamp, value: str,
                 deleted: bool = False):
        self.id = nid
        self.ts = ts
        self.value = value
        self.deleted = deleted
        self.children: List[NodeId] = []


class RGA:
    """树形 RGA 序列 CRDT，元素为单字符。

    操作携带显式锚点(parent)身份：insert 记录父节点 id，同一操作在不同副本
    apply 时挂到相同父节点，结构一致、合并无重复。乱序投递（父节点尚未到达）
    的操作进入 pending 缓冲，父节点到位后自动 flush。
    """

    def __init__(self, site_id: str = ""):
        self.site_id = site_id
        self._clock = 0
        self._context = DotContext()
        self._nodes: Dict[NodeId, _Node] = {}
        self._nodes[ROOT_ID] = _Node(ROOT_ID, LamportTimestamp(0, "root"), "")
        self._pending: List[tuple] = []   # (parent, text, site, base_seq)

    # ---- 内部 ----
    def _next_id(self) -> NodeId:
        self._clock += 1
        self._context.observe((self.site_id, self._clock))
        return (self.site_id, self._clock)

    def _ordered_children(self, node: _Node) -> List[NodeId]:
        """children 按 (ts, site, seq) 降序，保证确定性收敛。"""
        return sorted(node.children, key=lambda nid: (
            -self._nodes[nid].ts.counter,
            self._nodes[nid].ts.site_id,
            nid[1],
        ))

    def _walk_visible(self) -> List[NodeId]:
        """前序深度优先返回可见节点 id 列表（children 按时间戳降序）。"""
        result: List[NodeId] = []
        stack = [ROOT_ID]
        while stack:
            cur = stack.pop()
            node = self._nodes[cur]
            if cur != ROOT_ID and not node.deleted:
                result.append(cur)
            children = self._ordered_children(node)
            # 逆序压栈，保证时间戳最高的子节点最先弹出（前序）
            for cid in reversed(children):
                stack.append(cid)
        return result

    def _do_insert(self, parent: Optional[NodeId], text: str, site: str,
                   base_seq: int) -> List[NodeId]:
        """实际执行插入（幂等：已存在的节点跳过）。"""
        anchor = parent or ROOT_ID
        ids: List[NodeId] = []
        for i, ch in enumerate(text):
            nid = (site, base_seq + i)
            if nid in self._nodes:
                anchor = nid
                continue
            ts = LamportTimestamp(base_seq + i, site)
            node = _Node(nid, ts, ch)
            self._nodes[nid] = node
            self._nodes[anchor].children.append(nid)
            anchor = nid
            self._context.observe(nid)
            if site == self.site_id and nid[1] > self._clock:
                self._clock = nid[1]
            ids.append(nid)
        return ids

    def insert_text_after(self, parent: Optional[NodeId], text: str, site: str,
                          base_seq: int) -> List[NodeId]:
        """按显式锚点插入；父节点缺失则入 pending 缓冲，到位后自动 flush。"""
        if not text:
            return []
        if parent is not None and parent not in self._nodes:
            self._pending.append((parent, text, site, base_seq))
            return []
        ids = self._do_insert(parent, text, site, base_seq)
        self._drain_pending()
        return ids

    def _drain_pending(self) -> None:
        """反复尝试 flush 待处理操作，直到无进展（父节点全部到位）。"""
        progress = True
        while progress:
            progress = False
            still: List[tuple] = []
            for item in self._pending:
                parent, text, site, base_seq = item
                if parent is None or parent in self._nodes:
                    self._do_insert(parent, text, site, base_seq)
                    progress = True
                else:
                    still.append(item)
            self._pending = still

    def insert_after(self, anchor: Optional[NodeId], value: str,
                     nid: Optional[NodeId] = None) -> NodeId:
        anchor = anchor or ROOT_ID
        an = self._nodes[anchor]
        nid = nid or self._next_id()
        ts = LamportTimestamp(nid[1], nid[0])
        node = _Node(nid, ts, value)
        self._nodes[nid] = node
        an.children.append(nid)
        self._context.observe(nid)
        if nid[0] == self.site_id and nid[1] > self._clock:
            self._clock = nid[1]
        return nid

    def remove(self, nid: NodeId) -> bool:
        node = self._nodes.get(nid)
        if node is None:
            return False
        node.deleted = True
        return True

    def _anchor_before_visible_index(self, index: int) -> NodeId:
        """返回「可见下标 index 之前最后一个可见节点」作为插入锚点。"""
        if index <= 0:
            return ROOT_ID
        visible = self.visible_ids()
        if index - 1 < len(visible):
            return visible[index - 1]
        return visible[-1] if visible else ROOT_ID

    def insert_at_index(self, index: int, text: str) -> List[NodeId]:
        """本地插入：位置解析为锚点后，按本 site 连续 id 插入。"""
        if not text:
            return []
        anchor = self._anchor_before_visible_index(index)
        base = self._clock + 1
        return self.insert_text_after(anchor, text, self.site_id, base)

    def delete_range(self, index: int, length: int) -> List[NodeId]:
        visible = self.visible_ids()
        removed = visible[index:index + length]
        for nid in removed:
            self._nodes[nid].deleted = True
        return removed

    def visible_ids(self) -> List[NodeId]:
        return self._walk_visible()

    def to_string(self) -> str:
        return "".join(self._nodes[i].value for i in self.visible_ids())

    def length(self) -> int:
        return len(self.visible_ids())

    def index_of(self, nid: NodeId) -> Optional[int]:
        try:
            return self.visible_ids().index(nid)
        except ValueError:
            return None

    def merge(self, other: "RGA") -> "RGA":
        """合并两个 RGA：节点并集，删除取 OR，children 取并集，随后 flush pending。"""
        out = RGA(self.site_id or other.site_id)
        out._clock = max(self._clock, other._clock)
        out._context = self._context.join(other._context)
        ids = set(self._nodes) | set(other._nodes)
        for nid in ids:
            a = self._nodes.get(nid)
            b = other._nodes.get(nid)
            if a is None:
                node = _Node(b.id, b.ts, b.value, b.deleted)
                node.children = list(b.children)
                out._nodes[nid] = node
            elif b is None:
                node = _Node(a.id, a.ts, a.value, a.deleted)
                node.children = list(a.children)
                out._nodes[nid] = node
            else:
                node = _Node(a.id, a.ts, a.value, a.deleted or b.deleted)
                # children 并集（去重保序）
                seen = {}
                for cid in a.children + b.children:
                    seen[cid] = True
                node.children = list(seen.keys())
                out._nodes[nid] = node
        # 合并后父节点可能到位，flush 双方 pending
        out._pending = list(self._pending) + list(other._pending)
        out._drain_pending()
        return out

    def to_dict(self) -> dict:
        nodes = []
        for nid, node in self._nodes.items():
            if nid == ROOT_ID:
                continue
            nodes.append({
                "s": nid[0], "q": nid[1],
                "t": node.ts.to_dict(),
                "v": node.value,
                "d": node.deleted,
                "c": [{"s": c[0], "q": c[1]} for c in node.children],
            })
        return {
            "site": self.site_id, "clock": self._clock,
            "ctx": self._context.to_dict(), "nodes": nodes,
            "root": [{"s": c[0], "q": c[1]} for c in self._nodes[ROOT_ID].children],
            "pending": [{"p": [p[0], p[1]] if p else None, "t": t, "s": s, "q": q}
                        for p, t, s, q in self._pending],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "RGA":
        out = cls(d.get("site", ""))
        out._clock = d.get("clock", 0)
        from codeweave.crdt.version import DotContext
        out._context = DotContext.from_dict(d.get("ctx", {}))
        out._nodes = {ROOT_ID: _Node(ROOT_ID, LamportTimestamp(0, "root"), "")}
        for nd in d.get("nodes", []):
            nid = (nd["s"], nd["q"])
            node = _Node(nid, LamportTimestamp.from_dict(nd["t"]), nd["v"], nd.get("d", False))
            node.children = [(c["s"], c["q"]) for c in nd.get("c", [])]
            out._nodes[nid] = node
        out._nodes[ROOT_ID].children = [(c["s"], c["q"]) for c in d.get("root", [])]
        out._pending = [
            ((p["p"][0], p["p"][1]) if p.get("p") else None, p["t"], p["s"], p["q"])
            for p in d.get("pending", [])
        ]
        return out

    def __repr__(self) -> str:
        return f"RGA(len={self.length()}, text={self.to_string()[:40]!r})"
