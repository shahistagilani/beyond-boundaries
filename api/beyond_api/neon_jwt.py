"""Verify Neon Auth JWTs with a cached JWKS."""

from __future__ import annotations

import base64
import time
from typing import Any
from urllib.parse import urlparse

import httpx
import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from beyond_api.config import get_settings

_JWKS_CACHE: dict[str, Any] = {"fetched_at": 0.0, "keys": []}
_JWKS_TTL_SECONDS = 600


class NeonTokenError(Exception):
    """Raised when a Neon Auth JWT cannot be trusted."""


def auth_origin() -> str | None:
    settings = get_settings()
    base = settings.neon_auth_base_url
    if not base:
        return None
    parsed = urlparse(base)
    if not parsed.scheme or not parsed.netloc:
        return None
    return f"{parsed.scheme}://{parsed.netloc}"


def jwks_url() -> str | None:
    settings = get_settings()
    if settings.neon_auth_jwks_url:
        return settings.neon_auth_jwks_url
    if settings.neon_auth_base_url:
        return settings.neon_auth_base_url.rstrip("/") + "/.well-known/jwks.json"
    return None


def _decode_jwk(jwk: dict[str, Any]) -> Ed25519PublicKey:
    padded = jwk["x"] + "=" * (-len(jwk["x"]) % 4)
    return Ed25519PublicKey.from_public_bytes(base64.urlsafe_b64decode(padded))


def fetch_jwks(*, force: bool = False) -> list[dict[str, Any]]:
    now = time.time()
    if not force and _JWKS_CACHE["keys"] and now - _JWKS_CACHE["fetched_at"] < _JWKS_TTL_SECONDS:
        return _JWKS_CACHE["keys"]
    url = jwks_url()
    if not url:
        raise NeonTokenError("Neon Auth JWKS URL is not configured.")
    response = httpx.get(url, timeout=10.0)
    response.raise_for_status()
    keys = response.json().get("keys") or []
    _JWKS_CACHE["keys"] = keys
    _JWKS_CACHE["fetched_at"] = now
    return keys


def reset_jwks_cache() -> None:
    _JWKS_CACHE["keys"] = []
    _JWKS_CACHE["fetched_at"] = 0.0


def _key_for_token(token: str) -> Ed25519PublicKey:
    header = jwt.get_unverified_header(token)
    if header.get("alg") != "EdDSA":
        raise NeonTokenError("Neon Auth tokens must use EdDSA.")
    kid = header.get("kid")
    for force in (False, True):
        for jwk in fetch_jwks(force=force):
            if kid is None or jwk.get("kid") == kid:
                if jwk.get("kty") == "OKP" and jwk.get("crv") == "Ed25519":
                    return _decode_jwk(jwk)
    raise NeonTokenError("No matching Neon Auth signing key.")


def verify_neon_token(token: str) -> dict[str, Any]:
    origin = auth_origin()
    if not origin:
        raise NeonTokenError("NEON_AUTH_BASE_URL is not configured.")
    try:
        payload = jwt.decode(
            token,
            key=_key_for_token(token),
            algorithms=["EdDSA"],
            issuer=origin,
            audience=origin,
        )
    except NeonTokenError:
        raise
    except Exception as exc:
        raise NeonTokenError("Invalid Neon Auth token.") from exc
    if payload.get("banned") is True:
        raise NeonTokenError("This account is banned.")
    return payload
