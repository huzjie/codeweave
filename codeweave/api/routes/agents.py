"""智能体路由。"""
try:
    from fastapi import APIRouter  # type: ignore
    from pydantic import BaseModel  # type: ignore

    from codeweave.api.state import get_state

    router = APIRouter(prefix="/api/agents", tags=["agents"])

    class RunBody(BaseModel):
        task: str
        provider: str = "mock"

    class PlanBody(BaseModel):
        requirement: str

    @router.post("/run")
    def run_agent(body: RunBody):
        from codeweave.agents.provider import get_provider
        from codeweave.agents.base import Agent
        st = get_state()
        provider = get_provider(body.provider)
        agent = Agent(provider)
        res = agent.run(body.task)
        return {"ok": res.ok, "text": res.text, "error": res.error}

    @router.post("/plan")
    def plan(body: PlanBody):
        from codeweave.agents.planner import TaskPlanner
        st = get_state()
        planner = TaskPlanner()
        tasks = planner.plan(body.requirement, st.vfs.walk())
        return {"tasks": [t.to_dict() for t in tasks]}
except ImportError:  # noqa: BLE001
    router = None
