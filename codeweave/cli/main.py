"""codeweave CLI 入口。"""
from __future__ import annotations

import argparse
import json
import sys

from codeweave.workspace.vfs import VirtualFileSystem
from codeweave.workspace.snapshot import snapshot_of
from codeweave.agents.planner import TaskPlanner
from codeweave.agents.executor import ConcurrentExecutor
from codeweave.agents.base import Agent


def cmd_version(args):
    from codeweave import __version__
    print(f"codeweave {__version__}")


def cmd_doctor(args):
    """环境自检。"""
    ok = True
    from codeweave.agents.provider import ProviderRegistry
    providers = ProviderRegistry.names()
    print(f"[OK] providers: {', '.join(providers)}")
    try:
        v = VirtualFileSystem("doctor")
        v.create_file("probe.py", "print('ok')\n")
        print(f"[OK] VFS works, files={v.walk()}")
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"[FAIL] VFS: {e}")
    # CRDT 冒烟
    try:
        from codeweave.crdt.text import TextDoc
        a = TextDoc("a", "hello")
        b = TextDoc("b")
        b.apply(a.insert(5, " world"))
        m = a.merge(b)
        print(f"[OK] CRDT converged: {m.text()!r}")
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"[FAIL] CRDT: {e}")
    print("doctor " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def cmd_init(args):
    """初始化一个空工作区目录。"""
    vfs = VirtualFileSystem(args.site)
    vfs.mkdir("src")
    vfs.mkdir("tests")
    vfs.create_file("src/__init__.py", "")
    vfs.create_file("README.md", "# project\n")
    print(f"initialized workspace (site={args.site})")
    for p in vfs.walk():
        print("  ", p)


def cmd_plan(args):
    """规划子任务。"""
    planner = TaskPlanner()
    tasks = planner.plan(args.requirement)
    for t in tasks:
        print(f"- {t.path}: {t.instruction}")
    return 0


def cmd_run(args):
    """用智能体并发生成代码写入工作区。"""
    from codeweave.agents.provider import get_provider
    planner = TaskPlanner()
    tasks = planner.plan(args.requirement)
    agents = [Agent(get_provider(args.provider), name=f"agent-{i}") for i in range(args.agents)]
    executor = ConcurrentExecutor(agents, max_workers=args.workers)
    results = executor.execute(tasks)
    vfs = VirtualFileSystem(args.site)
    executor.apply_to(results, vfs)
    print(f"generated {len(results)} files:")
    for path in sorted(vfs.walk()):
        print(f"  {path} ({len(vfs.read(path) or '')} chars)")
    return 0


def cmd_serve(args):
    """启动控制面（FastAPI 优先，stdlib 兜底）。"""
    if args.fallback:
        from codeweave.api.fallback import serve
        serve(args.host, args.port)
        return 0
    try:
        import uvicorn  # type: ignore
    except ImportError:  # noqa: BLE001
        print("未安装 uvicorn，使用 stdlib 兜底服务器")
        from codeweave.api.fallback import serve
        serve(args.host, args.port)
        return 0
    uvicorn.run("codeweave.api.app:app", host=args.host, port=args.port)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="codeweave", description="CRDT 多智能体并发编码平台")
    p.add_argument("--version", action="store_true", help="显示版本")
    sub = p.add_subparsers(dest="cmd")

    p_doctor = sub.add_parser("doctor", help="环境自检")
    p_doctor.set_defaults(func=cmd_doctor)

    p_init = sub.add_parser("init", help="初始化工作区")
    p_init.add_argument("--site", default="local")
    p_init.set_defaults(func=cmd_init)

    p_plan = sub.add_parser("plan", help="规划子任务")
    p_plan.add_argument("requirement")
    p_plan.set_defaults(func=cmd_plan)

    p_run = sub.add_parser("run", help="多智能体并发生成代码")
    p_run.add_argument("requirement")
    p_run.add_argument("--provider", default="mock")
    p_run.add_argument("--agents", type=int, default=2)
    p_run.add_argument("--workers", type=int, default=4)
    p_run.add_argument("--site", default="local")
    p_run.set_defaults(func=cmd_run)

    p_serve = sub.add_parser("serve", help="启动控制面")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8000)
    p_serve.add_argument("--fallback", action="store_true", help="强制使用 stdlib 服务器")
    p_serve.set_defaults(func=cmd_serve)
    return p


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "version", False):
        cmd_version(args)
        return 0
    if not getattr(args, "cmd", None):
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
