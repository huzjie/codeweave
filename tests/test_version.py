"""版本向量测试。"""
import unittest

from codeweave.crdt.version import VersionVector, DotContext


class TestVersionVector(unittest.TestCase):
    def test_le(self):
        a = VersionVector({"x": 1})
        b = VersionVector({"x": 2})
        self.assertTrue(a <= b)
        self.assertFalse(b <= a)

    def test_concurrent(self):
        a = VersionVector({"x": 1})
        b = VersionVector({"y": 1})
        self.assertTrue(a.concurrent(b))

    def test_merge(self):
        a = VersionVector({"x": 1})
        b = VersionVector({"x": 2, "y": 3})
        m = a.merge(b)
        self.assertEqual(m.get("x"), 2)
        self.assertEqual(m.get("y"), 3)


class TestDotContext(unittest.TestCase):
    def test_next_dot(self):
        c = DotContext()
        self.assertEqual(c.next_dot("a"), ("a", 1))
        self.assertEqual(c.next_dot("a"), ("a", 2))

    def test_has(self):
        c = DotContext({"a": 3})
        self.assertTrue(c.has(("a", 3)))
        self.assertFalse(c.has(("a", 4)))


if __name__ == "__main__":
    unittest.main()
