"""stdlib 兜底服务器测试。"""
import json
import threading
import unittest
import urllib.request

from codeweave.api.fallback import serve, Handler
from http.server import ThreadingHTTPServer


class TestFallbackServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.srv.server_address[1]
        cls.thread = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_health(self):
        with urllib.request.urlopen(self.base + "/healthz") as r:
            d = json.loads(r.read())
        self.assertEqual(d["status"], "ok")

    def test_workspace_roundtrip(self):
        req = urllib.request.Request(
            self.base + "/api/workspace/files/probe.py", method="PUT",
            data=json.dumps({"content": "x=1\n"}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req):
            pass
        with urllib.request.urlopen(self.base + "/api/workspace/files") as r:
            d = json.loads(r.read())
        self.assertIn("probe.py", d["files"])


if __name__ == "__main__":
    unittest.main()
