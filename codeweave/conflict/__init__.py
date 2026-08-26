"""冲突检测与解决 —— 确定性合并 + 策略化裁决。"""
from codeweave.conflict.detect import ConflictDetector, Conflict, ConflictKind
from codeweave.conflict.resolve import ConflictResolver, ResolutionStrategy
from codeweave.conflict.review import MergeReview

__all__ = ["ConflictDetector", "Conflict", "ConflictKind",
           "ConflictResolver", "ResolutionStrategy", "MergeReview"]
