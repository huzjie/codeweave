# 多智能体编排

## 分工（TaskPlanner）

把整体需求拆成模块级子任务 `{path, instruction, language}`：
- 规则模式：按需求关键词映射到文件（零依赖、离线）
- LLM 模式：委托给规划 Agent 返回 JSON

## 并发执行（ConcurrentExecutor）

线程池并行调度多个 Agent，每个 Agent 认领一个子任务，互不阻塞。

## 冗余鲁棒（RedundantAgent）

同一任务多个 Agent 产出，按评分函数（完整性 + 结构特征）择优。

## 并行探索（ParallelExplorer）

多个分支独立探索，最后用 CRDT 语义合并 —— 并发编辑自动收敛，无锁、无协调。
