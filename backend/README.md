# Alertmanager AI Feishu

接收 Alertmanager 告警，调用 DeepSeek V4 Pro 分析，然后发送到飞书机器人。

## 配置

在 `backend` 目录创建 `.env`：

```env
AI_BASE_URL=https://api.deepseek.com
AI_API_KEY=your-deepseek-api-key
AI_MODEL=deepseek-v4-pro
AI_TIMEOUT_SECONDS=120
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your-token
PORT=8000
```

## 启动

```bash
cd /opt/alertmanager-ai-feishu/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

检查服务：

```bash
curl http://127.0.0.1:8000/health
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
