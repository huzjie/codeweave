"""集合/寄存器/计数器 CRDT 测试。"""
import unittest

from codeweave.crdt.counter import GCounter, PNCounter
from codeweave.crdt.register import LWWRegister
from codeweave.crdt.clock import LamportTimestamp
from codeweave.crdt.set import ORSet, GSet


class TestCounters(unittest.TestCase):
    def test_gcounter_merge(self):
        a = GCounter(); a.increment("a", 3)
        b = GCounter(); b.increment("b", 5)
        self.assertEqual(a.merge(b).value(), 8)

    def test_pncounter(self):
        p = PNCounter()
        p.increment("a", 10)
        p.decrement("a", 4)
        self.assertEqual(p.value(), 6)


class TestRegister(unittest.TestCase):
    def test_lww(self):
        a = LWWRegister(1, LamportTimestamp(1, "a"))
        b = LWWRegister(2, LamportTimestamp(2, "b"))
        self.assertEqual(a.merge(b).value, 2)


class TestSets(unittest.TestCase):
    def test_orset(self):
        s = ORSet("a")
        s.add("x"); s.add("y"); s.remove("x"); s.add("x")
        self.assertEqual(s.values(), {"x", "y"})

    def test_gset(self):
        g = GSet([1, 2])
        g.add(3)
        self.assertEqual(g.values(), {1, 2, 3})


if __name__ == "__main__":
    unittest.main()
