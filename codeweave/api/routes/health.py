"""健康检查路由。"""
try:
    from fastapi import APIRouter  # type: ignore
    router = APIRouter(tags=["health"])

    @router.get("/healthz")
    def healthz():
        return {"status": "ok", "service": "codeweave"}

    @router.get("/version")
    def version():
        from codeweave import __version__
        return {"version": __version__}
except ImportError:  # noqa: BLE001
    router = None
