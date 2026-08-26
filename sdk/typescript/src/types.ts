export interface PlanTask {
  path: string;
  instruction: string;
  language: string;
}

export interface RunResult {
  ok: boolean;
  text: string;
  error: string;
}
