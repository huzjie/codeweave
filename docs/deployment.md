# 部署

## Docker

```bash
docker build -t codeweave .
docker run --rm -p 8000:8000 codeweave
```

## docker-compose

```bash
docker compose up -d
```

## Kubernetes

```bash
kubectl apply -f deploy/k8s/
```

## Helm

```bash
helm install codeweave deploy/helm/
```

## 环境变量

| 变量 | 说明 |
|------|------|
| `OPENAI_API_KEY` | OpenAI |
| `DEEPSEEK_API_KEY` | DeepSeek |
| `QWEN_API_KEY` | 阿里千问 |
| `ANTHROPIC_API_KEY` | Anthropic |
