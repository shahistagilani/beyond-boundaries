"""ASGI wrapper that makes /api/mcp work with or without a trailing slash."""

from __future__ import annotations

from typing import Any


class EnsureMcpSlash:
    """Rewrite /api/mcp to /api/mcp/ before Starlette routing.

    Vercel does not reliably apply FastAPI HTTP middleware path changes, and a
    Mount at /api/mcp otherwise 404s or redirects the slashless path.
    """

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict, receive: Any, send: Any) -> None:
        if scope.get("type") == "http" and scope.get("path") == "/api/mcp":
            scope = dict(scope)
            scope["path"] = "/api/mcp/"
            raw = scope.get("raw_path")
            if raw in {b"/api/mcp", "/api/mcp"}:
                scope["raw_path"] = b"/api/mcp/"
        await self.app(scope, receive, send)
