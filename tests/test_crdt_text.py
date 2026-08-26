"""文本 CRDT 收敛性测试。"""
import unittest

from codeweave.crdt.text import TextDoc


class TestTextDoc(unittest.TestCase):
    def test_sequential_insert(self):
        d = TextDoc("a", "hello")
        d.insert(5, " world")
        self.assertEqual(d.text(), "hello world")

    def test_concurrent_insert_converges(self):
        x = TextDoc("x", "abc")
        y = TextDoc("y")
        o1 = x.insert(1, "X")
        o2 = y.insert(1, "Y")
        y.apply(o1)
        x.apply(o2)
        mx = x.merge(y)
        my = y.merge(x)
        self.assertEqual(mx.text(), my.text())

    def test_delete_idempotent(self):
        d = TextDoc("d", "abcdef")
        op = d.delete(2, 2)
        d.apply(op)
        d.apply(op)  # 幂等
        self.assertEqual(d.text(), "abef")

    def test_out_of_order_delivery(self):
        r = TextDoc("r")
        # parent 文档：site 'p' 插入 'AB'，A 节点 id 为 ('p',1)
        pdoc = TextDoc("p")
        parent_op = pdoc.insert(0, "AB")
        # child 文档：先应用 parent 得到 'AB'，再在 'A' 之后插入 'X'（parent=('p',1)）
        cdoc = TextDoc("c")
        cdoc.apply(parent_op)
        child_op = cdoc.insert(1, "X")
        # 乱序：先 apply child（父缺失 -> pending），再 apply parent（flush）
        r.apply(child_op)
        self.assertEqual(r.text(), "")
        r.apply(parent_op)
        self.assertEqual(sorted(r.text()), ["A", "B", "X"])

    def test_serialize_roundtrip(self):
        import codeweave.crdt.serialize as ser
        d = TextDoc("a", "hello world")
        j = ser.to_json(d)
        back = ser.from_json(j, TextDoc)
        self.assertEqual(back, d)

    def test_large_document(self):
        d = TextDoc("b")
        d.insert(0, "line " * 2000)
        self.assertEqual(d.length(), 10000)


if __name__ == "__main__":
    unittest.main()
