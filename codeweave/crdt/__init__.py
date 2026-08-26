"""CRDT 内核 —— 无冲突复制数据类型实现。"""
from codeweave.crdt.clock import LamportClock, LamportTimestamp, HybridLogicalClock, HLCTimestamp
from codeweave.crdt.version import VersionVector, DotContext
from codeweave.crdt.register import LWWRegister
from codeweave.crdt.counter import GCounter, PNCounter
from codeweave.crdt.set import GSet, TwoPhaseSet, ORSet
from codeweave.crdt.map import ORMap
from codeweave.crdt.rga import RGA
from codeweave.crdt.text import TextDoc, TextOp, TextCursor
from codeweave.crdt.tree import TreeCrdt
from codeweave.crdt.merge import join, merge_state
from codeweave.crdt.serialize import to_json, from_json

__all__ = [
    "LamportClock", "LamportTimestamp", "HybridLogicalClock", "HLCTimestamp",
    "VersionVector", "DotContext", "LWWRegister", "GCounter", "PNCounter",
    "GSet", "TwoPhaseSet", "ORSet", "ORMap", "RGA", "TextDoc", "TextOp",
    "TextCursor", "TreeCrdt", "join", "merge_state", "to_json", "from_json",
]
