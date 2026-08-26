# codeweave 架构设计

## 设计动机

传统多智能体编码是「轮流操作」：Agent A 写完，Agent B 才能接手。AgentRoom 论文
提出用 **CRDT（无冲突复制数据类型）** 让多个 LLM Agent 在同一共享工作区上
「真正并发」编辑，通过实时协同协议解决协调问题，实现模块级分工、冗余鲁棒性与
并行探索。codeweave 是这一范式的完整落地实现。

## 分层架构

```
┌──────────────────────────────────────────────────────┐
│  console (React)      sdk (Python/TypeScript)        │  接入层
├──────────────────────────────────────────────────────┤
│  api (FastAPI + stdlib fallback)   cli (argparse)     │  控制面
├──────────────────────────────────────────────────────┤
│  agents         conflict          sync                 │  领域层
│  planner·executor·redundant·explorer                   │
├──────────────────────────────────────────────────────┤
│  workspace (vfs·file·snapshot·sync)                   │  工作区
├──────────────────────────────────────────────────────┤
│  crdt (rga·version·ormap·lww·counter·set·tree)        │  内核
└──────────────────────────────────────────────────────┘
```

## 核心模块

### 1. CRDT 内核 (`codeweave/crdt/`)

| 模块 | 说明 |
|------|------|
| `clock.py` | Lamport 时钟、混合逻辑时钟(HLC) |
| `version.py` | 版本向量、点上下文(DotContext) |
| `rga.py` | 树形 RGA 序列 CRDT（文本底层） |
| `text.py` | 字符级协同文本 + 操作封装 |
| `register.py` | LWW 寄存器 |
| `counter.py` | G-Counter / PN-Counter |
| `set.py` | G-Set / 2P-Set / OR-Set |
| `map.py` | OR-Map |
| `tree.py` | 目录树 CRDT |
| `merge.py` / `serialize.py` | 合并与序列化 |

### 2. 工作区 (`codeweave/workspace/`)

- `vfs.py`：虚拟文件系统 = 目录树 + 文件集合，支持 CRDT 合并
- `file.py`：文件 CRDT（文本 + LWW 元数据）
- `snapshot.py`：快照/恢复
- `sync.py`：工作区级操作广播

### 3. 智能体编排 (`codeweave/agents/`)

- 9 个 Provider（OpenAI/Anthropic/DeepSeek/Qwen/Kimi/GLM/Gemini/Ollama/mock）
- `planner.py`：模块级任务分工
- `executor.py`：多智能体并发执行
- `redundant.py`：冗余投票择优
- `explorer.py`：并行探索 + CRDT 合并

## 收敛性保证

RGA 采用「树形 + 时间戳降序前序遍历」确定线性化顺序；操作携带显式锚点(parent)
与节点身份(site, seq)，保证同一操作在不同副本产生相同结构；乱序投递进 pending
缓冲，父节点到位后自动 flush。最终所有副本收敛到一致状态。
