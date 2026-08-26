"""FastAPI 控制面工厂。"""
from __future__ import annotations


def create_app():
    """创建 FastAPI 应用；未安装 fastapi 时抛 ImportError。"""
    try:
        from fastapi import FastAPI  # type: ignore
    except ImportError as e:  # noqa: BLE001
        raise ImportError("需要安装 fastapi 与 uvicorn：pip install fastapi uvicorn") from e

    app = FastAPI(title="codeweave", version="1.0.0",
                  description="CRDT 驱动的多智能体并发编码平台控制面")

    from codeweave.api.routes import health, workspace, sync, agents
    app.include_router(health.router)
    app.include_router(workspace.router)
    app.include_router(sync.router)
    app.include_router(agents.router)
    return app


# 模块级 app 实例（供 uvicorn codeweave.api.app:app 直接运行）
try:
    app = create_app()
except ImportError:
    app = None
