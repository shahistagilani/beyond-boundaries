"""Chat completions through Vercel AI Gateway."""

from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from beyond_api.config import get_settings
from beyond_api.embeddings import gateway_token

logger = logging.getLogger(__name__)


class ModelUnavailable(RuntimeError):
    """Raised when the gateway cannot be called."""


def complete(
    messages: list[dict[str, Any]],
    *,
    json_mode: bool = False,
    timeout: float = 25.0,
) -> str:
    settings = get_settings()
    token = gateway_token()
    if not token:
        raise ModelUnavailable("AI Gateway is not configured for this request.")
    payload: dict[str, Any] = {
        "model": settings.agent_model,
        "messages": messages,
        "temperature": 0.1,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    response = httpx.post(
        f"{settings.ai_gateway_base_url.rstrip('/')}/chat/completions",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=payload,
        timeout=timeout,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    if isinstance(content, list):
        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
    return str(content or "")


def complete_json(messages: list[dict[str, Any]]) -> dict[str, Any]:
    text = complete(messages, json_mode=True)
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("The model did not return JSON.")
    return json.loads(text[start : end + 1])
