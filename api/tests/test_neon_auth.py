"""Neon Auth JWT verification with a locally generated Ed25519 key."""

from __future__ import annotations

import base64
import time

import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ORIGIN = "https://auth.example.test"


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def _install_key(monkeypatch):
    private_key = Ed25519PrivateKey.generate()
    public_bytes = private_key.public_key().public_bytes_raw()
    jwk = {"kty": "OKP", "crv": "Ed25519", "kid": "test-key", "alg": "EdDSA", "x": _b64(public_bytes)}
    monkeypatch.setenv("NEON_AUTH_BASE_URL", f"{ORIGIN}/neondb/auth")
    monkeypatch.setenv("NEON_AUTH_JWKS_URL", f"{ORIGIN}/neondb/auth/.well-known/jwks.json")
    from beyond_api.config import get_settings
    from beyond_api import neon_jwt

    get_settings.cache_clear()
    neon_jwt.reset_jwks_cache()
    monkeypatch.setattr(neon_jwt, "fetch_jwks", lambda force=False: [jwk])
    return private_key


def _token(private_key, **claims):
    now = int(time.time())
    payload = {
        "sub": "user-1",
        "email": "admin@example.com",
        "role": "admin",
        "banned": False,
        "iss": ORIGIN,
        "aud": ORIGIN,
        "iat": now,
        "exp": now + 900,
        **claims,
    }
    return jwt.encode(payload, private_key, algorithm="EdDSA", headers={"kid": "test-key"})


def test_admin_jwt_can_create(client, monkeypatch):
    private_key = _install_key(monkeypatch)
    token = _token(private_key)
    response = client.post(
        "/api/v1/admin/opportunities",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "slug": "jwt-admin-draft",
            "title": "JWT admin draft",
            "category_code": "scholarship",
            "status_code": "draft",
            "official_url": "https://example.com/jwt-admin",
        },
    )
    assert response.status_code == 201, response.text
    assert response.json()["created_by"] == "admin@example.com"


def test_non_admin_jwt_is_forbidden(client, monkeypatch):
    private_key = _install_key(monkeypatch)
    token = _token(private_key, role="authenticated", email="student@example.com")
    response = client.get("/api/v1/admin/opportunities", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_banned_jwt_is_rejected(client, monkeypatch):
    private_key = _install_key(monkeypatch)
    token = _token(private_key, banned=True)
    response = client.get("/api/v1/admin/opportunities", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_admin_emails_allowlist(client, monkeypatch):
    private_key = _install_key(monkeypatch)
    monkeypatch.setenv("ADMIN_EMAILS", "owner@example.com")
    from beyond_api.config import get_settings

    get_settings.cache_clear()
    token = _token(private_key, role="authenticated", email="owner@example.com")
    response = client.get("/api/v1/admin/opportunities", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200


def test_service_token_still_works(client, admin_headers):
    response = client.get("/api/v1/admin/opportunities", headers=admin_headers)
    assert response.status_code == 200
