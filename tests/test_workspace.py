"""工作区 VFS 测试。"""
import unittest

from codeweave.workspace.vfs import VirtualFileSystem
from codeweave.workspace.snapshot import snapshot_of, restore_snapshot
from codeweave.workspace.sync import WorkspaceSync


class TestVFS(unittest.TestCase):
    def test_create_and_read(self):
        v = VirtualFileSystem("a")
        v.create_file("src/main.py", "print(1)\n")
        self.assertEqual(v.read("src/main.py"), "print(1)\n")

    def test_merge_files(self):
        a = VirtualFileSystem("a")
        a.create_file("src/a.py", "a")
        b = VirtualFileSystem("b")
        b.create_file("src/b.py", "b")
        m = a.merge(b)
        self.assertEqual(sorted(m.walk()), ["src/a.py", "src/b.py"])

    def test_concurrent_edit_converges(self):
        a = VirtualFileSystem("a")
        a.create_file("f.py", "x = 1\n")
        b = VirtualFileSystem("b")
        b.create_file("f.py", "x = 2\n")
        m = a.merge(b)
        # CRDT 语义下双方内容都会保留（确定性收敛）
        self.assertIn("1", m.read("f.py"))
        self.assertIn("2", m.read("f.py"))

    def test_snapshot(self):
        v = VirtualFileSystem("a")
        v.create_file("x.py", "a=1\n")
        v.create_file("y.py", "b=2\n")
        snap = snapshot_of(v)
        self.assertEqual(set(snap.files.keys()), {"x.py", "y.py"})
        v2 = VirtualFileSystem("b")
        restore_snapshot(v2, snap)
        self.assertEqual(v2.read("x.py"), "a=1\n")

    def test_sync_op(self):
        a = VirtualFileSystem("a")
        b = VirtualFileSystem("b")
        sa = WorkspaceSync(a)
        sb = WorkspaceSync(b)
        op = sa.create_file("z.py", "print('z')\n")
        sb.apply(op)
        self.assertEqual(b.read("z.py"), "print('z')\n")


if __name__ == "__main__":
    unittest.main()
