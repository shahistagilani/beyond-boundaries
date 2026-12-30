"""SSRF, upload sniffing, public field filtering, and rate limits."""

import time

import pytest
from sqlalchemy import text

from beyond_api.agent.fetch import PageFetchError, fetch_page_text
from beyond_api.blob import sniff_image_type
from beyond_api.rate_limit import hash_client_key, reset_rate_limits


def test_fetch_rejects_non_http_and_local_hosts():
    with pytest.raises(PageFetchError):
        fetch_page_text("file:///etc/passwd")
    with pytest.raises(PageFetchError):
        fetch_page_text("http://127.0.0.1/admin")
    with pytest.raises(PageFetchError):
        fetch_page_text("http://localhost/secret")
    with pytest.raises(PageFetchError):
        fetch_page_text("http://169.254.169.254/latest/meta-data")


def test_image_sniff_rejects_mismatched_bytes():
    assert sniff_image_type(b"\xff\xd8\xff\xe0rest") == "image/jpeg"
    assert sniff_image_type(b"not-an-image") is None


def _assert_public_opportunity(body: dict) -> None:
    assert "created_by" not in body
    assert "updated_by" not in body
    assert "deleted_at" not in body
    assert "slug" in body


def test_public_payloads_omit_editor_fields(client):
    listing = client.get("/api/v1/opportunities", params={"page_size": 1})
    assert listing.status_code == 200
    item = listing.json()["items"][0]
    _assert_public_opportunity(item)
    detail = client.get(f"/api/v1/opportunities/{item['slug']}")
    assert detail.status_code == 200
    _assert_public_opportunity(detail.json())
    search = client.get("/api/v1/opportunities/search", params={"q": "scholarship", "page_size": 1})
    assert search.status_code == 200
    _assert_public_opportunity(search.json()["items"][0])
    assert detail.headers["x-content-type-options"] == "nosniff"
    assert "frame-ancestors" in detail.headers["content-security-policy"]


def test_admin_payload_keeps_editor_fields(client, admin_headers):
    listing = client.get("/api/v1/admin/opportunities", params={"page_size": 1}, headers=admin_headers)
    assert listing.status_code == 200
    item = listing.json()["items"][0]
    assert "created_by" in item
    assert "updated_by" in item
    assert "deleted_at" in item


def _wait_for_fresh_window() -> None:
    # A fixed window can roll over mid-test and reset the counter.
    remaining = 60 - (int(time.time()) % 60)
    if remaining < 8:
        time.sleep(remaining + 0.05)


def test_search_rate_limit_uses_shared_store(client, db_session):
    reset_rate_limits()
    _wait_for_fresh_window()
    headers = {"X-Forwarded-For": "203.0.113.40"}
    last = None
    for _ in range(31):
        last = client.get("/api/v1/opportunities/search", params={"q": "scholarship"}, headers=headers)
    assert last is not None
    assert last.status_code == 429
    assert last.headers["retry-after"].isdigit()
    assert int(last.headers["retry-after"]) >= 1
    stored = db_session.execute(text("SELECT client_key, hit_count FROM rate_limits")).all()
    assert stored
    assert all(row.client_key != "203.0.113.40" for row in stored)
    assert hash_client_key("203.0.113.40") in {row.client_key for row in stored}
    assert any(row.hit_count >= 31 for row in stored)
    reset_rate_limits()


def test_admin_agent_rate_limit_uses_shared_store(client):
    reset_rate_limits()
    _wait_for_fresh_window()
    headers = {"X-Forwarded-For": "203.0.113.41"}
    last = None
    for _ in range(21):
        last = client.post("/api/v1/admin/agent/chat", headers=headers, json={"message": "hello"})
    assert last is not None
    assert last.status_code == 429
    assert last.headers["retry-after"].isdigit()
    reset_rate_limits()


def test_rate_limit_fails_open_when_store_errors(client, monkeypatch):
    def boom(*_args, **_kwargs):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr("beyond_api.rate_limit.get_engine", boom)
    response = client.get("/api/v1/opportunities/search", params={"q": "scholarship"})
    assert response.status_code == 200
