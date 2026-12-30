"""Duplicate detection for partial titles and URLs."""

from beyond_api.catalogue import find_duplicate_matches
from beyond_api.db import get_session_factory


def _ensure_flex(client, admin_headers) -> None:
    created = client.post(
        "/api/v1/admin/opportunities",
        headers=admin_headers,
        json={
            "slug": "flex-global-india",
            "title": "FLEX Global Program, India",
            "category_code": "exchange",
            "status_code": "published",
            "official_url": "https://india.afs.org/india/flex-global-program/",
            "application_url": "https://india.afs.org/india/flex-global-program/",
            "offered_by": "AFS India",
            "country": "India",
        },
    )
    assert created.status_code in {201, 409}, created.text


def test_partial_title_finds_flex_global(client, admin_headers):
    _ensure_flex(client, admin_headers)
    session = get_session_factory()()
    try:
        matches = find_duplicate_matches(session, title="FLEX Global")
    finally:
        session.close()
    slugs = {item["slug"] for item in matches}
    assert "flex-global-india" in slugs
    flex = next(item for item in matches if item["slug"] == "flex-global-india")
    assert "title" in flex["match_reasons"]


def test_official_url_match(client, admin_headers):
    _ensure_flex(client, admin_headers)
    session = get_session_factory()()
    try:
        matches = find_duplicate_matches(
            session,
            official_url="https://www.india.afs.org/india/flex-global-program",
        )
    finally:
        session.close()
    assert any(item["slug"] == "flex-global-india" and "url" in item["match_reasons"] for item in matches)


def test_mcp_find_duplicates_partial_title(client, admin_headers):
    _ensure_flex(client, admin_headers)
    client.post(
        "/api/mcp",
        headers={
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
            **admin_headers,
        },
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {"name": "pytest", "version": "0"},
            },
        },
    )
    response = client.post(
        "/api/mcp",
        headers={
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
            **admin_headers,
        },
        json={
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "find_duplicates", "arguments": {"title": "FLEX Global"}},
        },
    )
    assert response.status_code == 200, response.text
    assert "flex-global-india" in response.text
