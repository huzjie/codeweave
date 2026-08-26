"""冲突检测测试。"""
import unittest

from codeweave.conflict.detect import ConflictDetector, ConflictKind
from codeweave.conflict.resolve import ConflictResolver, ResolutionStrategy
from codeweave.workspace.vfs import VirtualFileSystem


class TestConflictDetector(unittest.TestCase):
    def test_same_file(self):
        a = VirtualFileSystem("a"); a.write("f.py", "x=1")
        b = VirtualFileSystem("b"); b.write("f.py", "x=2")
        det = ConflictDetector()
        conflicts = det.detect(a, b)
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0].kind, ConflictKind.SAME_FILE)

    def test_no_conflict(self):
        a = VirtualFileSystem("a"); a.write("f.py", "x=1")
        b = VirtualFileSystem("b"); b.write("g.py", "y=2")
        det = ConflictDetector()
        self.assertEqual(det.detect(a, b), [])


class TestConflictResolver(unittest.TestCase):
    def test_crdt_merge(self):
        a = VirtualFileSystem("a"); a.write("f.py", "x=1")
        b = VirtualFileSystem("b"); b.write("f.py", "x=2")
        r = ConflictResolver(ResolutionStrategy.CRDT_MERGE)
        merged = r.resolve(a, b)
        self.assertIsNotNone(merged.read("f.py"))

    def test_ours(self):
        a = VirtualFileSystem("a"); a.write("f.py", "x=1")
        b = VirtualFileSystem("b"); b.write("f.py", "x=2")
        r = ConflictResolver(ResolutionStrategy.OURS)
        self.assertEqual(r.resolve(a, b).read("f.py"), "x=1")


if __name__ == "__main__":
    unittest.main()
