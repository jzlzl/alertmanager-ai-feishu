# Alertmanager AI Feishu

接收 Alertmanager 告警，调用 OpenAI 兼容的大模型分析，然后发送到飞书机器人。

## 启动

```bash
cd /opt/alertmanager-ai-feishu/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
vi .env
python main.py
```

服务监听 `0.0.0.0:8000`。检查服务：

```bash
curl http://127.0.0.1:8000/health
```

## 配置

`backend/.env`：

```env
AI_BASE_URL=https://api.openai.com/v1
AI_API_KEY=your-ai-api-key
AI_MODEL=gpt-4o-mini
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your-token
PORT=8000
```

## Alertmanager

`config/alertmanager.yml`：

```yaml
global:
  resolve_timeout: 5m

route:
  group_by: ["alertname", "instance"]
  group_wait: 10s
  group_interval: 15s
  repeat_interval: 30m
  receiver: "ai-analysis"

receivers:
  - name: "ai-analysis"
    webhook_configs:
      - url: "http://172.18.245.185:8000/webhook/alertmanager"
        send_resolved: true
```

应用配置：

```bash
docker compose restart alertmanager
```
