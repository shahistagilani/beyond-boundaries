"""Optional LangSmith tracing. Off unless LANGSMITH_API_KEY is set."""

from __future__ import annotations

import os

from beyond_api.config import get_settings


def configure_tracing() -> bool:
    key = get_settings().langsmith_api_key
    if not key:
        os.environ.pop("LANGCHAIN_TRACING_V2", None)
        return False
    os.environ["LANGSMITH_API_KEY"] = key
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ.setdefault("LANGCHAIN_PROJECT", "beyond-boundaries-admin-agent")
    return True
