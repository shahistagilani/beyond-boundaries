"""Shared Postgres rate limit for expensive public search and admin agent routes.

Counts live in Neon so every serverless instance sees the same bucket. Client
addresses are hashed before they are stored. If the database check fails, the
request is allowed through and the error is logged.
"""

from __future__ import annotations

import hashlib
import logging
import time

from fastapi import Request
from sqlalchemy import text

from beyond_api.db import get_engine

logger = logging.getLogger("beyond_api.rate_limit")

# path prefix, limit, window seconds
LIMITS = (
    ("/api/v1/opportunities/search", 30, 60),
    ("/api/v1/admin/agent", 20, 60),
    ("/api/mcp", 60, 60),
)

_UPSERT = text(
    """
    WITH stale AS (
        DELETE FROM rate_limits
        WHERE ctid IN (
            SELECT ctid
            FROM rate_limits
            WHERE window_start < to_timestamp(:cutoff_epoch)
            LIMIT 25
        )
    ),
    upserted AS (
        INSERT INTO rate_limits (bucket, client_key, window_start, hit_count)
        VALUES (:bucket, :client_key, to_timestamp(:window_epoch), 1)
        ON CONFLICT (bucket, client_key, window_start)
        DO UPDATE SET hit_count = rate_limits.hit_count + 1
        RETURNING hit_count
    )
    SELECT hit_count FROM upserted
    """
)


class RateLimitExceeded(Exception):
    def __init__(self, retry_after: int) -> None:
        self.retry_after = max(1, retry_after)
        super().__init__("Too many requests. Wait a minute and try again.")


def _raw_client(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        first = forwarded.split(",", 1)[0].strip()
        if first:
            return first
    real_ip = request.headers.get("x-real-ip", "").strip()
    if real_ip:
        return real_ip
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def hash_client_key(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _rule_for(path: str) -> tuple[str, int, int] | None:
    return next((item for item in LIMITS if path == item[0] or path.startswith(item[0] + "/")), None)


def enforce_rate_limit(request: Request) -> None:
    rule = _rule_for(request.url.path)
    if rule is None:
        return
    bucket, limit, window = rule
    now = int(time.time())
    window_epoch = now - (now % window)
    retry_after = window - (now % window)
    client_key = hash_client_key(_raw_client(request))
    try:
        with get_engine().begin() as connection:
            hit_count = connection.execute(
                _UPSERT,
                {
                    "bucket": bucket,
                    "client_key": client_key,
                    "window_epoch": window_epoch,
                    "cutoff_epoch": window_epoch - window,
                },
            ).scalar_one()
    except RateLimitExceeded:
        raise
    except Exception:
        logger.exception("Rate limit check failed; allowing the request")
        return
    if hit_count > limit:
        raise RateLimitExceeded(retry_after)


def reset_rate_limits() -> None:
    """Clear stored counters. Used by tests."""
    try:
        with get_engine().begin() as connection:
            connection.execute(text("DELETE FROM rate_limits"))
    except Exception:
        logger.exception("Could not reset rate limits")
