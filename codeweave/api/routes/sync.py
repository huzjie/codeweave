"""同步路由。"""
try:
    from fastapi import APIRouter, Request  # type: ignore
    from pydantic import BaseModel  # type: ignore

    from codeweave.api.state import get_state

    router = APIRouter(prefix="/api/sync", tags=["sync"])

    class SyncBody(BaseModel):
        type: str
        site_id: str = ""
        seq: int = 0
        payload: dict = None
        meta: dict = None

    @router.post("/apply")
    async def apply_sync(body: SyncBody):
        from codeweave.sync.protocol import SyncMessage, MessageType
        from codeweave.workspace.sync import WorkspaceOp
        st = get_state()
        msg = SyncMessage(type=MessageType(body.type), site_id=body.site_id,
                          seq=body.seq, payload=body.payload, meta=body.meta or {})
        with st.lock:
            if body.type == "op" and body.payload:
                op = WorkspaceOp.from_dict(body.payload)
                from codeweave.workspace.sync import WorkspaceSync
                WorkspaceSync(st.vfs).apply(op)
        return {"ok": True, "seq": st.next_seq()}
except ImportError:  # noqa: BLE001
    router = None
