import { PlanTask, RunResult } from "./types";

export class CodeweaveClient {
  private baseUrl: string;
  private token: string;

  constructor(baseUrl = "http://127.0.0.1:8000", token = "") {
    this.baseUrl = baseUrl.replace(/\/$/, "");
    this.token = token;
  }

  private async request<T>(method: string, path: string, body?: unknown): Promise<T> {
    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (this.token) headers["Authorization"] = "Bearer " + this.token;
    const res = await fetch(this.baseUrl + path, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
    if (!res.ok) throw new Error(`${method} ${path} -> HTTP ${res.status}`);
    return (await res.json()) as T;
  }

  health(): Promise<{ status: string }> {
    return this.request("GET", "/healthz");
  }

  listFiles(): Promise<{ files: string[] }> {
    return this.request("GET", "/api/workspace/files");
  }

  readFile(path: string): Promise<{ path: string; content: string }> {
    return this.request("GET", "/api/workspace/files/" + path.replace(/^\//, ""));
  }

  writeFile(path: string, content: string): Promise<{ ok: boolean }> {
    return this.request("PUT", "/api/workspace/files/" + path.replace(/^\//, ""), { content });
  }

  deleteFile(path: string): Promise<{ ok: boolean }> {
    return this.request("DELETE", "/api/workspace/files/" + path.replace(/^\//, ""));
  }

  runAgent(task: string, provider = "mock"): Promise<RunResult> {
    return this.request("POST", "/api/agents/run", { task, provider });
  }

  plan(requirement: string): Promise<{ tasks: PlanTask[] }> {
    return this.request("POST", "/api/agents/plan", { requirement });
  }
}
