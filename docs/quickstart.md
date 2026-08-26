# 快速开始

## 安装（核心零依赖）

```bash
# 克隆
git clone https://github.com/huzjie/codeweave.git
cd codeweave

# 可选：安装控制面依赖（FastAPI）
pip install -r requirements.txt
```

## 5 分钟上手

```bash
# 1. 环境自检（离线可跑）
python -m codeweave.cli.main doctor

# 2. 初始化工作区
python -m codeweave.cli.main init --site my-agent

# 3. 规划子任务
python -m codeweave.cli.main plan "实现一个 API 服务和核心逻辑"

# 4. 多智能体并发生成代码（mock 模式，离线）
python -m codeweave.cli.main run "实现一个 API 服务" --provider mock --agents 3

# 5. 启动控制面
python -m codeweave.cli.main serve
```

## 用真实模型

```bash
export DEEPSEEK_API_KEY=sk-xxx
python -m codeweave.cli.main run "实现一个 API 服务" --provider deepseek
```

## Python SDK

```python
from codeweave_sdk import CodeweaveClient
c = CodeweaveClient("http://127.0.0.1:8000")
c.write_file("src/app.py", "print('hi')\n")
print(c.list_files())
```

## 核心 API 直用

```python
from codeweave import TextDoc
a = TextDoc("agent-1", "hello")
b = TextDoc("agent-2")
b.apply(a.insert(5, " world"))
merged = a.merge(b)
print(merged.text())   # 并发编辑后收敛
```
