# Provider 配置

| Provider | 环境变量 | 默认模型 |
|----------|----------|----------|
| openai | `OPENAI_API_KEY` | gpt-4.1-mini |
| anthropic | `ANTHROPIC_API_KEY` | claude-sonnet-4-5 |
| deepseek | `DEEPSEEK_API_KEY` | deepseek-chat |
| qwen | `QWEN_API_KEY` | qwen-plus |
| kimi | `KIMI_API_KEY` | moonshot-v1-8k |
| glm | `GLM_API_KEY` | glm-4-flash |
| gemini | `GEMINI_API_KEY` | gemini-2.5-flash |
| ollama | （本地，无需 key） | qwen2.5:7b |
| mock | （离线确定性） | mock-1 |

所有云端 Provider 均走 OpenAI 兼容接口，可自定义 `base_url`。
