"""Admin authentication for humans (Neon JWT) and services (ADMIN_API_TOKEN)."""

from __future__ import annotations

import hmac
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from beyond_api.config import get_settings
from beyond_api.neon_jwt import NeonTokenError, verify_neon_token

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AdminIdentity:
    actor: str
    email: str | None
    source: str


def _admin_emails() -> set[str]:
    raw = get_settings().admin_emails or ""
    return {item.strip().lower() for item in raw.split(",") if item.strip()}


def _role_is_admin(role: object) -> bool:
    if isinstance(role, str):
        return role == "admin"
    if isinstance(role, list):
        return "admin" in role
    return False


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
    email = str(payload.get("email") or "").strip()
    if not (_role_is_admin(payload.get("role")) or email.lower() in _admin_emails()):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Signed in, but this account is not an admin.",
        )
    return AdminIdentity(actor=email or str(payload.get("sub") or "admin"), email=email or None, source="neon")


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
