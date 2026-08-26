"""文档层 —— 文本编辑、diff/patch、游标。"""
from codeweave.doc.editor import Editor, Edit
from codeweave.doc.diff import LineDiff, diff_lines, apply_patch, Patch, PatchHunk
from codeweave.doc.cursor import Cursor

__all__ = ["Editor", "Edit", "LineDiff", "diff_lines", "apply_patch",
           "Patch", "PatchHunk", "Cursor"]
