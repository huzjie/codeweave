"""codeweave 控制面 REST 客户端（零依赖 urllib）。"""
from __future__ import annotations

import json
import urllib.request
import urllib.error
from typing import Dict, List, Optional

from codeweave_sdk.errors import CodeweaveError


class CodeweaveClient:
    """控制面客户端。"""

    def __init__(self, base_url: str = "http://127.0.0.1:8000", token: str = "",
                 timeout: int = 30):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout

    def _request(self, method: str, path: str, body: Optional[dict] = None) -> dict:
        url = self.base_url + path
        data = json.dumps(body).encode("utf-8") if body is not None else None
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:  # noqa: BLE001
            raise CodeweaveError(f"{method} {path} -> HTTP {e.code}: {e.read().decode('utf-8', 'ignore')}") from e
        except urllib.error.URLError as e:  # noqa: BLE001
            raise CodeweaveError(f"{method} {path} -> {e.reason}") from e

    # ---- 健康 ----
    def health(self) -> dict:
        return self._request("GET", "/healthz")

    def version(self) -> str:
        return self._request("GET", "/version").get("version", "")

    # ---- 工作区 ----
    def list_files(self) -> List[str]:
        return self._request("GET", "/api/workspace/files").get("files", [])

    def read_file(self, path: str) -> str:
        return self._request("GET", "/api/workspace/files/" + path.lstrip("/")).get("content", "")

    def write_file(self, path: str, content: str) -> dict:
        return self._request("PUT", "/api/workspace/files/" + path.lstrip("/"), {"content": content})

    def delete_file(self, path: str) -> dict:
        return self._request("DELETE", "/api/workspace/files/" + path.lstrip("/"))

    def tree(self, path: str = "/") -> dict:
        return self._request("GET", "/api/workspace/tree?path=" + path)

    # ---- 同步 ----
    def apply_op(self, kind: str, path: str, content: str = "") -> dict:
        return self._request("POST", "/api/sync/apply",
                             {"type": "op", "payload": {"kind": kind, "path": path, "content": content}})

    # ---- 智能体 ----
    def run_agent(self, task: str, provider: str = "mock") -> dict:
        return self._request("POST", "/api/agents/run", {"task": task, "provider": provider})

    def plan(self, requirement: str) -> List[dict]:
        return self._request("POST", "/api/agents/plan", {"requirement": requirement}).get("tasks", [])
