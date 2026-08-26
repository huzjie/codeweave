FROM python:3.12-slim

WORKDIR /app

# 依赖（核心零依赖，API 需 FastAPI）
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "-m", "codeweave.cli.main", "serve", "--host", "0.0.0.0", "--port", "8000"]
