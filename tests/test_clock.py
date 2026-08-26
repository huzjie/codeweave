"""逻辑时钟测试。"""
import unittest

from codeweave.crdt.clock import LamportClock, LamportTimestamp


class TestLamportClock(unittest.TestCase):
    def test_tick(self):
        c = LamportClock("a")
        self.assertEqual(c.tick(), 1)
        self.assertEqual(c.tick(), 2)

    def test_observe(self):
        c = LamportClock("a")
        c.observe(10)
        self.assertGreater(c.counter, 10)

    def test_timestamp_order(self):
        self.assertTrue(LamportTimestamp(1, "a") < LamportTimestamp(2, "a"))
        self.assertTrue(LamportTimestamp(1, "a") < LamportTimestamp(1, "b"))


if __name__ == "__main__":
    unittest.main()
