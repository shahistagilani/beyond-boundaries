"""Duplicate writes are rejected on every admin write path."""

from beyond_api.db import get_session_factory
from beyond_api.models import Opportunity


def _archive(client, headers, opportunity_id: str) -> None:
    client.patch(
        f"/api/v1/admin/opportunities/{opportunity_id}",
        headers=headers,
        json={"status_code": "archived"},
    )


def _create(client, headers, **overrides):
    payload = {
        "slug": overrides.pop("slug"),
        "title": overrides.pop("title"),
        "category_code": "scholarship",
        "status_code": "draft",
        "official_url": overrides.pop("official_url"),
        "offered_by": overrides.pop("offered_by", "TEST Organiser"),
        **overrides,
    }
    return client.post("/api/v1/admin/opportunities", headers=headers, json=payload)


def test_admin_create_blocks_normalised_official_url(client, admin_headers):
    first = _create(
        client,
        admin_headers,
        slug="test-dup-url-one",
        title="TEST-Duplicate URL One",
        official_url="https://www.example.com/dup-url/?utm_source=newsletter",
    )
    assert first.status_code == 201, first.text
    second = _create(
        client,
        admin_headers,
        slug="test-dup-url-two",
        title="TEST-Duplicate URL Two",
        official_url="http://example.com/dup-url",
    )
    assert second.status_code == 409, second.text
    detail = second.json()["detail"]
    assert "TEST-Duplicate URL One" in detail["message"]
    assert detail["existing"]["edit_path"].startswith("/admin/opportunities/")
    _archive(client, admin_headers, first.json()["id"])


def test_admin_update_blocks_duplicate_title_and_organiser(client, admin_headers):
    first = _create(
        client,
        admin_headers,
        slug="test-dup-title-one",
        title="TEST-Shared Title",
        official_url="https://example.com/dup-title-one",
        offered_by="Example Trust",
    )
    second = _create(
        client,
        admin_headers,
        slug="test-dup-title-two",
        title="TEST-Other Title",
        official_url="https://example.com/dup-title-two",
        offered_by="Example Trust",
    )
    assert first.status_code == 201 and second.status_code == 201
    patched = client.patch(
        f"/api/v1/admin/opportunities/{second.json()['id']}",
        headers=admin_headers,
        json={"title": "Shared Title"},
    )
    assert patched.status_code == 409, patched.text
    assert patched.json()["detail"]["existing"]["slug"] == "test-dup-title-one"
    _archive(client, admin_headers, first.json()["id"])
    _archive(client, admin_headers, second.json()["id"])


def test_portal_url_with_different_titles_is_allowed(client, admin_headers):
    first = _create(
        client,
        admin_headers,
        slug="test-portal-csss",
        title="TEST-Portal Scheme Alpha",
        official_url="https://scholarships.gov.in/",
        offered_by="TEST Ministry Alpha",
    )
    second = _create(
        client,
        admin_headers,
        slug="test-portal-yasasvi",
        title="TEST-Portal Scheme Beta",
        official_url="https://www.scholarships.gov.in",
        offered_by="TEST Ministry Beta",
    )
    assert first.status_code == 201, first.text
    assert second.status_code == 201, second.text
    _archive(client, admin_headers, first.json()["id"])
    _archive(client, admin_headers, second.json()["id"])


def test_portal_url_still_blocks_same_title_and_organiser(client, admin_headers):
    first = _create(
        client,
        admin_headers,
        slug="test-portal-same-one",
        title="TEST-Portal Same Scheme",
        official_url="https://scholarships.gov.in/",
        offered_by="TEST Portal Ministry",
    )
    assert first.status_code == 201, first.text
    second = _create(
        client,
        admin_headers,
        slug="test-portal-same-two",
        title="TEST-Portal Same Scheme",
        official_url="https://scholarships.gov.in/",
        offered_by="TEST Portal Ministry",
    )
    assert second.status_code == 409, second.text
    assert second.json()["detail"]["reason"] == "title_and_organiser"
    _archive(client, admin_headers, first.json()["id"])


def test_related_programmes_with_different_urls_are_allowed(client, admin_headers):
    first = _create(
        client,
        admin_headers,
        slug="test-fulbright-nehru",
        title="TEST-Fulbright-Nehru Master's Fellowships",
        official_url="https://example.com/fulbright-nehru",
        offered_by="USIEF",
    )
    second = _create(
        client,
        admin_headers,
        slug="test-fulbright-degree",
        title="TEST-Fulbright Degree Program for International Students",
        official_url="https://example.com/fulbright-degree",
        offered_by="USIEF",
    )
    assert first.status_code == 201, first.text
    assert second.status_code == 201, second.text
    _archive(client, admin_headers, first.json()["id"])
    _archive(client, admin_headers, second.json()["id"])


def test_archived_duplicate_asks_to_reopen(client, admin_headers):
    first = _create(
        client,
        admin_headers,
        slug="test-dup-archived",
        title="TEST-Archived Duplicate",
        official_url="https://example.com/dup-archived",
    )
    assert first.status_code == 201
    archived = client.patch(
        f"/api/v1/admin/opportunities/{first.json()['id']}",
        headers=admin_headers,
        json={"status_code": "archived"},
    )
    assert archived.status_code == 200
    second = _create(
        client,
        admin_headers,
        slug="test-dup-archived-again",
        title="TEST-Archived Duplicate Copy",
        official_url="https://example.com/dup-archived",
    )
    assert second.status_code == 409
    assert "archived" in second.json()["detail"]["message"].lower()
    assert "Reopen" in second.json()["detail"]["message"]


def test_mcp_create_and_update_block_duplicates(client, admin_headers):
    first = _create(
        client,
        admin_headers,
        slug="test-dup-mcp",
        title="TEST-MCP Duplicate",
        official_url="https://example.com/dup-mcp",
    )
    assert first.status_code == 201
    client.post(
        "/api/mcp",
        headers={"Accept": "application/json, text/event-stream", "Content-Type": "application/json", **admin_headers},
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "pytest", "version": "0"}},
        },
    )
    created = client.post(
        "/api/mcp",
        headers={"Accept": "application/json, text/event-stream", "Content-Type": "application/json", **admin_headers},
        json={
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "create_opportunity_draft",
                "arguments": {
                    "slug": "test-dup-mcp-copy",
                    "title": "TEST-MCP Duplicate Copy",
                    "category_code": "scholarship",
                    "official_url": "https://example.com/dup-mcp/",
                },
            },
        },
    )
    assert created.status_code == 200, created.text
    assert "already in the catalogue" in created.text
    other = _create(
        client,
        admin_headers,
        slug="test-dup-mcp-other",
        title="TEST-MCP Other",
        official_url="https://example.com/dup-mcp-other",
    )
    updated = client.post(
        "/api/mcp",
        headers={"Accept": "application/json, text/event-stream", "Content-Type": "application/json", **admin_headers},
        json={
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "update_opportunity",
                "arguments": {"opportunity_id": other.json()["id"], "official_url": "https://example.com/dup-mcp"},
            },
        },
    )
    assert "already in the catalogue" in updated.text
    _archive(client, admin_headers, first.json()["id"])
    _archive(client, admin_headers, other.json()["id"])


def test_agent_does_not_save_a_duplicate(client, admin_headers, monkeypatch):
    from beyond_api.agent import graph as graph_module

    first = _create(
        client,
        admin_headers,
        slug="test-dup-agent",
        title="TEST-Agent Duplicate",
        official_url="https://example.com/dup-agent",
    )
    assert first.status_code == 201
    extracted = {
        "slug": "test-dup-agent-copy",
        "title": "TEST-Agent Duplicate Copy",
        "category_code": "scholarship",
        "status_code": "draft",
        "official_url": "https://example.com/dup-agent",
        "summary": "A mocked extraction.",
        "country": "India",
    }
    monkeypatch.setattr(graph_module, "complete_json", lambda messages: dict(extracted))
    response = client.post(
        "/api/v1/admin/agent/chat",
        headers=admin_headers,
        json={"message": "Add a draft for TEST-Agent Duplicate Copy from these notes."},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["draft"] is None
    assert body["waiting_for_confirmation"] is False
    assert "already in the catalogue" in body["reply"]
    assert body["duplicates"][0]["slug"] == "test-dup-agent"
    session = get_session_factory()()
    try:
        saved = session.query(Opportunity).filter(Opportunity.slug == "test-dup-agent-copy").one_or_none()
        assert saved is None
    finally:
        session.close()
    _archive(client, admin_headers, first.json()["id"])
