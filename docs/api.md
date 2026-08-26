# HTTP API 参考

## 健康检查

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/healthz` | 存活探针 |
| GET | `/version` | 版本号 |

## 工作区

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/workspace/files` | 列出所有文件 |
| GET | `/api/workspace/files/{path}` | 读文件 |
| PUT | `/api/workspace/files/{path}` | 写文件 `{"content": "..."}` |
| DELETE | `/api/workspace/files/{path}` | 删文件 |
| GET | `/api/workspace/tree?path=/` | 目录树 |

## 同步

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/sync/apply` | 应用一条工作区操作 |

```json
{"type": "op", "payload": {"kind": "write_file", "path": "src/a.py", "content": "..."}}
```

## 智能体

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/agents/run` | 执行智能体 `{"task": "...", "provider": "mock"}` |
| POST | `/api/agents/plan` | 规划子任务 `{"requirement": "..."}` |

## 鉴权

可选 `Authorization: Bearer <token>` 头；由部署层反向代理注入。
