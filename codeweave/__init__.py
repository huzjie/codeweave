"""
codeweave — CRDT 驱动的多智能体并发编码平台。

让多个 AI 智能体在同一共享代码库上「真正并发」地协作，
基于无冲突复制数据类型(CRDT)实现无锁合并、模块级分工与并行探索。

核心能力：
  * RGA 文本 CRDT —— 字符级并发编辑 + 墓碑删除，天然收敛
  * 版本向量 + 因果上下文 —— 精确追踪操作因果与并发关系
  * OR-Map / LWW Register / 计数器 / OR-Set —— 通用状态 CRDT
  * 虚拟文件系统 —— 工作区即一棵可合并的 CRDT 树
  * 多智能体编排 —— 规划 / 并发执行 / 冗余投票 / 并行探索
  * 冲突检测与解决 —— 确定性合并 + 策略化裁决
"""

__version__ = "1.0.0"
__author__ = "codeweave contributors"
__license__ = "Apache-2.0"

from codeweave.crdt import (  # noqa: F401
    LamportClock,
    LamportTimestamp,
    HybridLogicalClock,
    HLCTimestamp,
    VersionVector,
    DotContext,
    LWWRegister,
    GCounter,
    PNCounter,
    GSet,
    TwoPhaseSet,
    ORSet,
    ORMap,
    RGA,
    TextDoc,
    TextOp,
    TextCursor,
    TreeCrdt,
    join,
    merge_state,
    to_json,
    from_json,
)
