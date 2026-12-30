"""Admin authentication for humans (Neon JWT) and services (ADMIN_API_TOKEN)."""

from __future__ import annotations

import hmac
import time
from dataclasses import dataclass
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import text

from beyond_api.config import get_settings
from beyond_api.db import get_session_factory
from beyond_api.neon_jwt import NeonTokenError, verify_neon_token

bearer_scheme = HTTPBearer(auto_error=False)

_USER_CACHE: dict[str, tuple[float, dict[str, Any] | None]] = {}
_USER_CACHE_TTL_SECONDS = 60


@dataclass(frozen=True)
class AdminIdentity:
    actor: str
    email: str | None
    source: str


def _admin_emails() -> set[str]:
    raw = get_settings().admin_emails or ""
    return {item.strip().lower() for item in raw.split(",") if item.strip()}


def _role_contains_admin(role: object) -> bool:
    if not isinstance(role, str) or not role.strip():
        return False
    tokens = {part.strip().lower() for part in role.replace(";", ",").replace(" ", ",").split(",") if part.strip()}
    return "admin" in tokens


def reset_auth_user_cache() -> None:
    _USER_CACHE.clear()


def lookup_auth_user(user_id: str) -> dict[str, Any] | None:
    now = time.time()
    cached = _USER_CACHE.get(user_id)
    if cached and now - cached[0] < _USER_CACHE_TTL_SECONDS:
        return cached[1]
    session = get_session_factory()()
    try:
        row = session.execute(
            text(
                """
                SELECT id::text AS id, email, role, banned
                FROM neon_auth."user"
                WHERE id::text = :user_id
                """
            ),
            {"user_id": user_id},
        ).mappings().first()
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not check the admin role.",
        ) from exc
    finally:
        session.close()
    record = dict(row) if row else None
    _USER_CACHE[user_id] = (now, record)
    return record


def resolve_admin_token(token: str) -> AdminIdentity:
    settings = get_settings()
    expected = settings.admin_api_token
    if expected and hmac.compare_digest(token, expected):
        return AdminIdentity(actor="service", email=None, source="service")
    try:
        payload = verify_neon_token(token)
    except NeonTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    user_id = str(payload.get("sub") or payload.get("id") or "").strip()
    email = str(payload.get("email") or "").strip()
    record = lookup_auth_user(user_id) if user_id else None
    if record and record.get("email"):
        email = str(record["email"]).strip() or email
    banned = bool(record and record.get("banned") is True) or payload.get("banned") is True
    if banned:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is banned.",
        )
    db_admin = bool(record and _role_contains_admin(record.get("role")))
    if not (db_admin or email.lower() in _admin_emails()):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Signed in, but this account is not an admin.",
        )
    return AdminIdentity(actor=email or user_id or "admin", email=email or None, source="neon")


def require_admin_identity(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> AdminIdentity:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin endpoints require a Neon Auth JWT or the service ADMIN_API_TOKEN.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return resolve_admin_token(credentials.credentials)


def require_admin(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> str:
    return require_admin_identity(credentials).actor
