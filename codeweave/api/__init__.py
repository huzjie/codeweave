"""API 控制面 —— 提供 HTTP 接口（FastAPI 优先，stdlib 兜底）。"""
from codeweave.api.app import create_app

__all__ = ["create_app"]
