import json
from typing import Any

import httpx

from app.config import settings
from app.utils.logger import logger


SYSTEM_PROMPT = """你是一个服务器告警分析助手。
根据 Alertmanager 告警内容，输出简洁、可执行的中文报告，包含：
1. 告警概述（告警名称、严重级别、服务、开始时间）
2. 可能原因（只根据输入证据判断，不要编造事实）
3. 排查建议（按优先级列出）
4. 解决方案与验证方式
如果信息不足，明确写出需要人工确认的内容。不要执行任何生产操作。
"""


def _alert_text(payload: dict[str, Any]) -> str:
    """Keep the model input focused on the Alertmanager payload."""
    return json.dumps(payload, ensure_ascii=False, indent=2)


async def analyze_with_ai(payload: dict[str, Any]) -> str:
    if not settings.AI_API_KEY:
        raise RuntimeError("AI_API_KEY is not configured")

    url = f"{settings.AI_BASE_URL.rstrip('/')}/chat/completions"
    body = {
        "model": settings.AI_MODEL,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"请分析下面的 Alertmanager 告警：\n\n{_alert_text(payload)}",
            },
        ],
    }
    headers = {"Authorization": f"Bearer {settings.AI_API_KEY}"}
    timeout = httpx.Timeout(settings.AI_TIMEOUT_SECONDS)
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(url, headers=headers, json=body)
        response.raise_for_status()
        data = response.json()
    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("AI response does not contain message content") from exc


async def send_to_feishu(message: str) -> None:
    if not settings.FEISHU_WEBHOOK_URL:
        raise RuntimeError("FEISHU_WEBHOOK_URL is not configured")

    body = {"msg_type": "text", "content": {"text": message}}
    timeout = httpx.Timeout(settings.HTTP_TIMEOUT_SECONDS)
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(settings.FEISHU_WEBHOOK_URL, json=body)
        response.raise_for_status()
        result = response.json()
    if result.get("code", 0) != 0:
        raise RuntimeError(f"Feishu rejected message: {result}")


async def analyze_and_notify(payload: dict[str, Any]) -> None:
    try:
        analysis = await analyze_with_ai(payload)
        alert_count = len(payload.get("alerts", []))
        message = f"Alertmanager 告警分析（{alert_count} 条）\n\n{analysis}"
        await send_to_feishu(message)
        logger.info("Processed {} Alertmanager alerts", alert_count)
    except Exception:
        # The webhook has already been acknowledged; retain the error in logs.
        logger.exception("Failed to analyze or notify Alertmanager payload")
