"""Shared Postgres rate limit for expensive public search and admin agent routes.

Counts live in Neon so every serverless instance sees the same bucket. The
client address is normalized to a network prefix and hashed before storage.
A sliding window keeps a burst that crosses a minute boundary from resetting.
If the database check fails, the request is allowed through and the error is logged.
"""

from __future__ import annotations

import hashlib
import ipaddress
import logging
import time
from dataclasses import dataclass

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
    SELECT
        upserted.hit_count AS current_hits,
        COALESCE((
            SELECT previous.hit_count
            FROM rate_limits AS previous
            WHERE previous.bucket = :bucket
              AND previous.client_key = :client_key
              AND previous.window_start = to_timestamp(:prev_epoch)
        ), 0) AS previous_hits
    FROM upserted
    """
)


class RateLimitExceeded(Exception):
    def __init__(self, retry_after: int, limit: int) -> None:
        self.retry_after = max(1, retry_after)
        self.limit = limit
        super().__init__("Too many requests. Wait a minute and try again.")


@dataclass(frozen=True)
class RateLimitStatus:
    limit: int
    remaining: int
    retry_after: int


def _strip_port(value: str) -> str:
    raw = value.strip().strip('"')
    if raw.startswith("[") and "]" in raw:
        return raw[1 : raw.index("]")]
    if raw.count(":") == 1 and "." in raw:
        host, port = raw.rsplit(":", 1)
        if port.isdigit():
            return host
    return raw


def normalize_client_network(raw: str) -> str:
    """Group rotating client addresses that share a network.

    IPv4 is grouped by /24 and IPv6 by /64 so one caller whose egress address
    changes inside that network still shares a counter. The stored value is a
    hash of this network, never the raw address.
    """
    host = _strip_port(raw)
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return host or "unknown"
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped is not None:
        address = address.ipv4_mapped
    if isinstance(address, ipaddress.IPv4Address):
        return str(ipaddress.ip_network(f"{address}/24", strict=False))
    return str(ipaddress.ip_network(f"{address}/64", strict=False))


def _raw_client(request: Request) -> str:
    for header in ("x-real-ip", "x-vercel-forwarded-for", "x-forwarded-for"):
        value = request.headers.get(header, "")
        if not value:
            continue
        first = value.split(",", 1)[0].strip()
        if first:
            return first
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def hash_client_key(raw: str) -> str:
    return hashlib.sha256(normalize_client_network(raw).encode("utf-8")).hexdigest()


def rule_for(path: str) -> tuple[str, int, int] | None:
    return next((item for item in LIMITS if path == item[0] or path.startswith(item[0] + "/")), None)


def enforce_rate_limit(request: Request) -> RateLimitStatus | None:
    rule = rule_for(request.url.path)
    if rule is None:
        return None
    bucket, limit, window = rule
    now = time.time()
    window_epoch = int(now) - (int(now) % window)
    elapsed = now - window_epoch
    retry_after = max(1, int(window - elapsed))
    client_key = hash_client_key(_raw_client(request))
    try:
        with get_engine().begin() as connection:
            row = connection.execute(
                _UPSERT,
                {
                    "bucket": bucket,
                    "client_key": client_key,
                    "window_epoch": window_epoch,
                    "prev_epoch": window_epoch - window,
                    "cutoff_epoch": window_epoch - window,
                },
            ).one()
    except RateLimitExceeded:
        raise
    except Exception:
        logger.exception("Rate limit check failed; allowing the request")
        return None
    previous_weight = max(0.0, (window - elapsed) / window)
    estimated = float(row.current_hits) + float(row.previous_hits) * previous_weight
    remaining = max(0, int(limit - estimated))
    if estimated > limit:
        raise RateLimitExceeded(retry_after, limit)
    return RateLimitStatus(limit=limit, remaining=remaining, retry_after=retry_after)


def reset_rate_limits() -> None:
    """Clear stored counters. Used by tests."""
    try:
        with get_engine().begin() as connection:
            connection.execute(text("DELETE FROM rate_limits"))
    except Exception:
        logger.exception("Could not reset rate limits")
