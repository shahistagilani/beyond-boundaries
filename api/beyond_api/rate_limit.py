"""Small in-process rate limit for expensive public and agent routes.

Vercel may run more than one instance, so this is a per-instance guard rather
than a global quota. It still stops a single client from hammering one worker.
"""

from __future__ import annotations

import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request, status

_HITS: dict[str, deque[float]] = defaultdict(deque)

LIMITS = (
    ("/api/v1/opportunities/search", 30, 60),
    ("/api/v1/admin/agent", 20, 60),
    ("/api/mcp", 60, 60),
)


def _client_key(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",", 1)[0].strip() or "unknown"
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def enforce_rate_limit(request: Request) -> None:
    path = request.url.path
    rule = next((item for item in LIMITS if path == item[0] or path.startswith(item[0] + "/")), None)
    if rule is None:
        return
    _, limit, window = rule
    now = time.monotonic()
    bucket = _HITS[f"{_client_key(request)}:{rule[0]}"]
    while bucket and now - bucket[0] > window:
        bucket.popleft()
    if len(bucket) >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Wait a minute and try again.",
        )
    bucket.append(now)


def reset_rate_limits() -> None:
    _HITS.clear()
