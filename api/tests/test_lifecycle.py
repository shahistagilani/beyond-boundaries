"""Public reads hide expired opportunities using Asia/Kolkata dates."""

from datetime import timedelta

from beyond_api.time import india_today


def _create(client, headers, **overrides):
    slug = overrides.pop("slug")
    payload = {
        "slug": slug,
        "title": overrides.pop("title", "TEST-Lifecycle fixture"),
        "category_code": "scholarship",
        "status_code": "published",
        "official_url": overrides.pop("official_url", f"https://example.com/lifecycle/{slug}"),
        "summary": "Lifecycle fixture scholarship",
        **overrides,
    }
    response = client.post("/api/v1/admin/opportunities", headers=headers, json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_expired_hidden_from_public_list_detail_and_search(client, admin_headers):
    yesterday = (india_today() - timedelta(days=1)).isoformat()
    created = _create(
        client,
        admin_headers,
        slug="expired-lifecycle",
        title="TEST-Expired lifecycle scholarship",
        application_deadline=yesterday,
        is_rolling=False,
    )
    assert created["is_open"] is False

    listed = client.get("/api/v1/opportunities", params={"page_size": 100})
    slugs = {item["slug"] for item in listed.json()["items"]}
    assert "expired-lifecycle" not in slugs

    detail = client.get("/api/v1/opportunities/expired-lifecycle")
    assert detail.status_code == 404

    search = client.get("/api/v1/opportunities/search", params={"q": "TEST-Expired lifecycle scholarship"})
    search_slugs = {item["slug"] for item in search.json()["items"]}
    assert "expired-lifecycle" not in search_slugs

    admin_detail = client.get(f"/api/v1/admin/opportunities/{created['id']}", headers=admin_headers)
    assert admin_detail.status_code == 200
    assert admin_detail.json()["is_open"] is False

    hidden_when_filtered = client.get(
        "/api/v1/admin/opportunities",
        headers=admin_headers,
        params={"include_expired": False, "page_size": 200},
    )
    filtered_slugs = {item["slug"] for item in hidden_when_filtered.json()["items"]}
    assert "expired-lifecycle" not in filtered_slugs

    visible_to_admin = client.get(
        "/api/v1/admin/opportunities",
        headers=admin_headers,
        params={"include_expired": True, "page_size": 200},
    )
    admin_slugs = {item["slug"] for item in visible_to_admin.json()["items"]}
    assert "expired-lifecycle" in admin_slugs


def test_deadline_today_in_india_still_open(client, admin_headers):
    today = india_today().isoformat()
    created = _create(
        client,
        admin_headers,
        slug="due-today-lifecycle",
        title="TEST-Due today lifecycle scholarship",
        application_deadline=today,
    )
    assert created["is_open"] is True
    detail = client.get("/api/v1/opportunities/due-today-lifecycle")
    assert detail.status_code == 200
    assert detail.json()["is_open"] is True


def test_rolling_with_past_deadline_stays_open(client, admin_headers):
    yesterday = (india_today() - timedelta(days=1)).isoformat()
    created = _create(
        client,
        admin_headers,
        slug="rolling-lifecycle",
        title="TEST-Rolling lifecycle scholarship",
        application_deadline=yesterday,
        is_rolling=True,
    )
    assert created["is_open"] is True
    detail = client.get("/api/v1/opportunities/rolling-lifecycle")
    assert detail.status_code == 200


def test_null_deadline_stays_open(client, admin_headers):
    created = _create(
        client,
        admin_headers,
        slug="unknown-deadline-lifecycle",
        title="TEST-Unknown deadline lifecycle scholarship",
        application_deadline=None,
    )
    assert created["is_open"] is True
    assert client.get("/api/v1/opportunities/unknown-deadline-lifecycle").status_code == 200


def test_draft_is_not_public(client, admin_headers):
    created = _create(
        client,
        admin_headers,
        slug="draft-lifecycle",
        title="TEST-Draft lifecycle scholarship",
        status_code="draft",
    )
    assert created["is_open"] is False
    assert client.get("/api/v1/opportunities/draft-lifecycle").status_code == 404
    listed = client.get(
        "/api/v1/admin/opportunities",
        headers=admin_headers,
        params={"status": "draft", "page_size": 200},
    )
    slugs = {item["slug"] for item in listed.json()["items"]}
    assert "draft-lifecycle" in slugs


def test_india_today_uses_kolkata(monkeypatch):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from beyond_api import time as time_module

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            # 2026-12-31 20:00 UTC is already 2027-01-01 in Asia/Kolkata.
            instant = datetime(2026, 12, 31, 20, 0, tzinfo=ZoneInfo("UTC"))
            return instant.astimezone(tz) if tz else instant

    monkeypatch.setattr(time_module, "datetime", FrozenDateTime)
    assert time_module.india_today().isoformat() == "2027-01-01"
