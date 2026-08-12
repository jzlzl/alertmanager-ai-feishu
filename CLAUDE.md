# Alertmanager AI Feishu

## 项目说明

Python 后端服务，基于 FastAPI 构建，用于将 Alertmanager 告警交给大模型分析并发送到飞书。

## 技术栈

| 类型 | 选型 |
|------|------|
| Web 框架 | FastAPI |
| HTTP 客户端 | httpx |
| 日志 | loguru |
| 配置 | pydantic-settings |

## 开发约定

- 配置项添加到 `backend/app/config.py`，使用大写环境变量。
- 业务逻辑放在 `backend/app/services/`。
- `POST /webhook/alertmanager` 只负责接收并安排后台处理。
- AI 建议只能作为人工参考，不自动执行生产操作。
