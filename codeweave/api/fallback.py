"""stdlib HTTP 兜底服务器 —— 无需 FastAPI 即可运行控制面。"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from codeweave.api.state import get_state


def _json(handler, obj, status=200):
    body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class Handler(BaseHTTPRequestHandler):
    def _read_body(self):
        n = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(n) if n else b""

    def do_GET(self):
        st = get_state()
        path = self.path.split("?", 1)[0]
        if path == "/healthz":
            return _json(self, {"status": "ok", "service": "codeweave"})
        if path == "/version":
            from codeweave import __version__
            return _json(self, {"version": __version__})
        if path == "/api/workspace/files":
            with st.lock:
                return _json(self, {"files": st.vfs.walk()})
        if path.startswith("/api/workspace/files/"):
            fp = path[len("/api/workspace/files/"):]
            with st.lock:
                return _json(self, {"path": fp, "content": st.vfs.read(fp) or ""})
        return _json(self, {"error": "not found"}, 404)

    def do_PUT(self):
        st = get_state()
        path = self.path.split("?", 1)[0]
        body = json.loads(self._read_body().decode("utf-8") or "{}")
        if path.startswith("/api/workspace/files/"):
            fp = path[len("/api/workspace/files/"):]
            with st.lock:
                st.vfs.write(fp, body.get("content", ""))
            return _json(self, {"path": fp, "ok": True})
        return _json(self, {"error": "not found"}, 404)

    def do_POST(self):
        st = get_state()
        path = self.path.split("?", 1)[0]
        body = json.loads(self._read_body().decode("utf-8") or "{}")
        if path == "/api/sync/apply":
            from codeweave.workspace.sync import WorkspaceOp, WorkspaceSync
            with st.lock:
                op = WorkspaceOp.from_dict(body.get("payload", body))
                WorkspaceSync(st.vfs).apply(op)
            return _json(self, {"ok": True, "seq": st.next_seq()})
        if path == "/api/agents/run":
            from codeweave.agents.provider import get_provider
            from codeweave.agents.base import Agent
            provider = get_provider(body.get("provider", "mock"))
            res = Agent(provider).run(body.get("task", ""))
            return _json(self, {"ok": res.ok, "text": res.text, "error": res.error})
        return _json(self, {"error": "not found"}, 404)

    def log_message(self, *args):
        pass


def serve(host: str = "127.0.0.1", port: int = 8000):
    """启动 stdlib 兜底服务器。"""
    srv = ThreadingHTTPServer((host, port), Handler)
    print(f"codeweave control plane listening on http://{host}:{port} (stdlib mode)")
    srv.serve_forever()
