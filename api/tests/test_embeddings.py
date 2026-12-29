"""Embedding auth, hybrid search, and backfill with a mocked gateway client."""

from beyond_api.embeddings import gateway_token
from beyond_api.oidc import reset_request_oidc_token, set_request_oidc_token


def _unit_vector(lead: float) -> list[float]:
    vector = [0.0] * 1536
    vector[0] = lead
    vector[1] = 1.0 - abs(lead)
    return vector


def test_gateway_token_prefers_request_oidc_header(monkeypatch):
    monkeypatch.delenv("AI_GATEWAY_API_KEY", raising=False)
    monkeypatch.delenv("VERCEL_OIDC_TOKEN", raising=False)
    handle = set_request_oidc_token("request-oidc-token")
    try:
        assert gateway_token() == "request-oidc-token"
    finally:
        reset_request_oidc_token(handle)


def test_hybrid_search_uses_mocked_embeddings(client, admin_headers, monkeypatch):
    created = client.post(
        "/api/v1/admin/opportunities",
        headers=admin_headers,
        json={
            "slug": "america-exchange-fixture",
            "title": "Academic year in the United States",
            "category_code": "exchange",
            "status_code": "published",
            "official_url": "https://example.com/us-exchange",
            "summary": "A fully funded school exchange living with a host family in the United States.",
            "description": "Students spend a year in a U.S. high school.",
            "country": "United States",
            "tags": "exchange, school, USA",
        },
    )
    assert created.status_code == 201, created.text

    def fake_embed_texts(texts):
        vectors = []
        for text in texts:
            lowered = text.lower()
            if "america" in lowered or "united states" in lowered or "u.s." in lowered:
                vectors.append(_unit_vector(0.95))
            else:
                vectors.append(_unit_vector(0.05))
        return vectors

    monkeypatch.setattr("beyond_api.embeddings.embeddings_configured", lambda: True)
    monkeypatch.setattr("beyond_api.queries.embeddings_configured", lambda: True)
    monkeypatch.setattr("beyond_api.embeddings.embed_texts", fake_embed_texts)
    monkeypatch.setattr("beyond_api.queries.embed_query", lambda query: fake_embed_texts([query])[0])
    monkeypatch.setattr(
        "beyond_api.queries.backfill_missing_embeddings",
        lambda session, limit=20: {"attempted": 0, "updated": 0, "skipped": 0},
    )

    # Give the fixture an embedding so hybrid ranking can run.
    from beyond_api.db import get_session_factory
    from beyond_api.models import Opportunity
    from sqlalchemy import select

    session = get_session_factory()()
    try:
        row = session.scalar(select(Opportunity).where(Opportunity.slug == "america-exchange-fixture"))
        row.embedding = _unit_vector(0.95)
        session.commit()
    finally:
        session.close()

    response = client.get(
        "/api/v1/opportunities/search",
        params={"q": "fully funded exchange to America for school students", "page_size": 10},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ranking"] == "hybrid"
    slugs = [item["slug"] for item in body["items"]]
    assert "america-exchange-fixture" in slugs
    assert slugs[0] == "america-exchange-fixture"


def test_search_falls_back_when_embeddings_unavailable(client):
    response = client.get("/api/v1/opportunities/search", params={"q": "scholarship"})
    assert response.status_code == 200
    assert response.json()["ranking"] == "full_text"


def test_backfill_missing_embeddings(db_session, monkeypatch):
    from beyond_api.embeddings import backfill_missing_embeddings
    from beyond_api.models import Opportunity
    from sqlalchemy import select

    monkeypatch.setattr("beyond_api.embeddings.embeddings_configured", lambda: True)
    monkeypatch.setattr(
        "beyond_api.embeddings.embed_texts",
        lambda texts: [_unit_vector(0.2) for _ in texts],
    )
    result = backfill_missing_embeddings(db_session, limit=5)
    assert result["updated"] >= 1
    filled = db_session.scalar(select(Opportunity).where(Opportunity.embedding.is_not(None)))
    assert filled is not None
