"""SSRF, upload sniffing, public field filtering, and rate limits."""

import pytest

from beyond_api.agent.fetch import PageFetchError, fetch_page_text
from beyond_api.blob import sniff_image_type
from beyond_api.rate_limit import reset_rate_limits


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


def test_public_detail_hides_editor_fields(client):
    listing = client.get("/api/v1/opportunities", params={"page_size": 1})
    assert listing.status_code == 200
    slug = listing.json()["items"][0]["slug"]
    detail = client.get(f"/api/v1/opportunities/{slug}")
    assert detail.status_code == 200
    body = detail.json()
    assert body["created_by"] == ""
    assert body["updated_by"] is None
    assert body["deleted_at"] is None
    assert detail.headers["x-content-type-options"] == "nosniff"
    assert "frame-ancestors" in detail.headers["content-security-policy"]


def test_search_rate_limit(client):
    reset_rate_limits()
    last = None
    for _ in range(31):
        last = client.get("/api/v1/opportunities/search", params={"q": "scholarship"})
    assert last is not None
    assert last.status_code == 429
    reset_rate_limits()
