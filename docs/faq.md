# FAQ

**Q: 核心是否真的零依赖？**
A: 是。`codeweave/crdt`、`workspace`、`agents`、`conflict`、`sync` 全部只用标准库。
只有控制面可选依赖 FastAPI，未安装时自动回退到 stdlib HTTP 服务器。

**Q: mock 模式能干什么？**
A: 离线端到端演示多智能体并发 + CRDT 收敛，不联网、不消耗 token。

**Q: 并发编辑真的不会冲突吗？**
A: CRDT 保证**收敛**（所有副本最终一致），不是「无差异」。语义冲突由
`conflict` 模块检测并策略化裁决。

**Q: 如何接入真实模型？**
A: 设对应环境变量（如 `DEEPSEEK_API_KEY`），CLI 加 `--provider deepseek`。
