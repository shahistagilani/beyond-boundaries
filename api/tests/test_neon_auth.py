"""Neon Auth JWT verification with a locally generated Ed25519 key."""

from __future__ import annotations

import base64
import time
import uuid

import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from sqlalchemy import text

ORIGIN = "https://auth.example.test"


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def _install_key(monkeypatch):
    private_key = Ed25519PrivateKey.generate()
    public_bytes = private_key.public_key().public_bytes_raw()
    jwk = {"kty": "OKP", "crv": "Ed25519", "kid": "test-key", "alg": "EdDSA", "x": _b64(public_bytes)}
    monkeypatch.setenv("NEON_AUTH_BASE_URL", f"{ORIGIN}/neondb/auth")
    monkeypatch.setenv("NEON_AUTH_JWKS_URL", f"{ORIGIN}/neondb/auth/.well-known/jwks.json")
    monkeypatch.delenv("ADMIN_EMAILS", raising=False)
    from beyond_api.config import get_settings
    from beyond_api import neon_jwt
    from beyond_api.auth import reset_auth_user_cache

    get_settings.cache_clear()
    neon_jwt.reset_jwks_cache()
    reset_auth_user_cache()
    monkeypatch.setattr(neon_jwt, "fetch_jwks", lambda force=False: [jwk])
    return private_key


def _token(private_key, **claims):
    now = int(time.time())
    payload = {
        "sub": "user-1",
        "email": "admin@example.com",
        "role": "authenticated",
        "banned": False,
        "iss": ORIGIN,
        "aud": ORIGIN,
        "iat": now,
        "exp": now + 900,
        **claims,
    }
    return jwt.encode(payload, private_key, algorithm="EdDSA", headers={"kid": "test-key"})


def _upsert_user(user_id: str, email: str, role: str | None, banned: bool | None = False) -> None:
    from beyond_api.db import get_session_factory

    session = get_session_factory()()
    try:
        session.execute(
            text(
                '''
                INSERT INTO neon_auth."user" (id, name, email, "emailVerified", role, banned)
                VALUES (:id, :name, :email, true, :role, :banned)
                ON CONFLICT (id) DO UPDATE
                SET email = EXCLUDED.email, role = EXCLUDED.role, banned = EXCLUDED.banned
                '''
            ),
            {"id": user_id, "name": email, "email": email, "role": role, "banned": banned},
        )
        session.commit()
    finally:
        session.close()


def test_authenticated_jwt_with_db_admin_role_is_allowed(client, monkeypatch):
    private_key = _install_key(monkeypatch)
    user_id = str(uuid.uuid4())
    _upsert_user(user_id, "admin@example.com", "admin")
    token = _token(private_key, sub=user_id, role="authenticated", email="admin@example.com")
    response = client.post(
        "/api/v1/admin/opportunities",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "slug": "jwt-admin-draft",
            "title": "TEST-JWT admin draft",
            "category_code": "scholarship",
            "status_code": "draft",
            "official_url": "https://example.com/jwt-admin",
        },
    )
    assert response.status_code == 201, response.text
    assert response.json()["created_by"] == "admin@example.com"
    client.patch(
        f"/api/v1/admin/opportunities/{response.json()['id']}",
        headers={"Authorization": f"Bearer {token}"},
        json={"status_code": "archived"},
    )


def test_db_role_user_is_forbidden(client, monkeypatch):
    private_key = _install_key(monkeypatch)
    user_id = str(uuid.uuid4())
    _upsert_user(user_id, "student@example.com", "user")
    token = _token(private_key, sub=user_id, role="authenticated", email="student@example.com")
    response = client.get("/api/v1/admin/opportunities", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403
    assert response.json()["detail"] == "Signed in, but this account is not an admin."


def test_banned_db_user_is_forbidden(client, monkeypatch):
    private_key = _install_key(monkeypatch)
    user_id = str(uuid.uuid4())
    _upsert_user(user_id, "banned@example.com", "admin", banned=True)
    token = _token(private_key, sub=user_id, role="authenticated", email="banned@example.com")
    response = client.get("/api/v1/admin/opportunities", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403
    assert response.json()["detail"] == "This account is banned."


def test_admin_emails_allowlist(client, monkeypatch):
    private_key = _install_key(monkeypatch)
    monkeypatch.setenv("ADMIN_EMAILS", "owner@example.com")
    from beyond_api.config import get_settings

    get_settings.cache_clear()
    user_id = str(uuid.uuid4())
    _upsert_user(user_id, "owner@example.com", "user")
    token = _token(private_key, sub=user_id, role="authenticated", email="owner@example.com")
    response = client.get("/api/v1/admin/opportunities", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200


def test_service_token_still_works(client, admin_headers):
    response = client.get("/api/v1/admin/opportunities", headers=admin_headers)
    assert response.status_code == 200
