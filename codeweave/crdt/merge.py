"""合并工具 —— 半格 join 操作。"""
from __future__ import annotations

from typing import Any


def merge_state(a: Any, b: Any) -> Any:
    """对两个可合并状态执行 join。"""
    if a is None:
        return b
    if b is None:
        return a
    if hasattr(a, "merge"):
        return a.merge(b)
    if isinstance(a, dict) and isinstance(b, dict):
        return {**a, **b}
    if isinstance(a, list) and isinstance(b, list):
        return a + b
    return b


def join(*states: Any) -> Any:
    """依次 join 多个状态。"""
    result = states[0] if states else None
    for s in states[1:]:
        result = merge_state(result, s)
    return result
