"""工作区路由。"""
try:
    from fastapi import APIRouter  # type: ignore
    from pydantic import BaseModel  # type: ignore

    from codeweave.api.state import get_state

    router = APIRouter(prefix="/api/workspace", tags=["workspace"])

    class FileBody(BaseModel):
        content: str = ""

    @router.get("/files")
    def list_files():
        st = get_state()
        with st.lock:
            return {"files": st.vfs.walk()}

    @router.get("/files/{path:path}")
    def read_file(path: str):
        st = get_state()
        with st.lock:
            return {"path": path, "content": st.vfs.read(path) or ""}

    @router.put("/files/{path:path}")
    def write_file(path: str, body: FileBody):
        st = get_state()
        with st.lock:
            st.vfs.write(path, body.content)
            return {"path": path, "ok": True}

    @router.delete("/files/{path:path}")
    def delete_file(path: str):
        st = get_state()
        with st.lock:
            return {"path": path, "ok": st.vfs.delete_file(path)}

    @router.get("/tree")
    def tree(path: str = "/"):
        st = get_state()
        with st.lock:
            return {"path": path, "entries": st.vfs.list_dir(path)}
except ImportError:  # noqa: BLE001
    router = None
