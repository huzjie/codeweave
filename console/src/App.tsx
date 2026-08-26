import { useEffect, useState } from "react";

interface Status {
  status?: string;
  service?: string;
}

export default function App() {
  const [files, setFiles] = useState<string[]>([]);
  const [current, setCurrent] = useState<string>("");
  const [content, setContent] = useState<string>("");
  const [health, setHealth] = useState<Status>({});
  const [task, setTask] = useState<string>("");
  const [result, setResult] = useState<string>("");
  const [busy, setBusy] = useState(false);

  const refresh = () => {
    fetch("/api/workspace/files")
      .then((r) => r.json())
      .then((d) => setFiles(d.files || []))
      .catch(() => setFiles([]));
    fetch("/healthz")
      .then((r) => r.json())
      .then((d) => setHealth(d))
      .catch(() => setHealth({}));
  };

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 3000);
    return () => clearInterval(id);
  }, []);

  const open = (p: string) => {
    setCurrent(p);
    fetch("/api/workspace/files/" + p)
      .then((r) => r.json())
      .then((d) => setContent(d.content || ""));
  };

  const save = () => {
    fetch("/api/workspace/files/" + current, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content }),
    }).then(() => refresh());
  };

  const run = () => {
    setBusy(true);
    fetch("/api/agents/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task, provider: "mock" }),
    })
      .then((r) => r.json())
      .then((d) => { setResult(d.text || d.error || ""); refresh(); })
      .finally(() => setBusy(false));
  };

  return (
    <div className="app">
      <header className="topbar">
        <span className="logo">codeweave</span>
        <span className="status-dot" data-ok={!!health.status} />
        <span className="sub">CRDT 多智能体并发编码控制台</span>
      </header>
      <div className="layout">
        <aside className="sidebar">
          <div className="side-title">工作区文件</div>
          <button className="btn" onClick={refresh}>刷新</button>
          <ul>
            {files.map((f) => (
              <li key={f} className={f === current ? "active" : ""} onClick={() => open(f)}>
                {f}
              </li>
            ))}
          </ul>
        </aside>
        <main className="content">
          <div className="pane">
            <div className="pane-title">编辑器 — {current || "未选择文件"}</div>
            <textarea
              className="editor"
              value={content}
              onChange={(e) => setContent(e.target.value)}
              spellCheck={false}
            />
            <button className="btn" onClick={save} disabled={!current}>保存</button>
          </div>
          <div className="pane">
            <div className="pane-title">智能体任务</div>
            <input
              className="task-input"
              placeholder="例如：实现一个 API 服务"
              value={task}
              onChange={(e) => setTask(e.target.value)}
            />
            <button className="btn" onClick={run} disabled={busy}>
              {busy ? "执行中…" : "并发生成"}
            </button>
            <pre className="result">{result}</pre>
          </div>
        </main>
      </div>
    </div>
  );
}
