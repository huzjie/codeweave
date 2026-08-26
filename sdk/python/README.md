# codeweave Python SDK

零依赖 REST 客户端。

```python
from codeweave_sdk import CodeweaveClient

c = CodeweaveClient("http://127.0.0.1:8000")
print(c.health())
c.write_file("src/app.py", "print('hello')\n")
print(c.list_files())
print(c.run_agent("实现一个 API 服务"))
```
