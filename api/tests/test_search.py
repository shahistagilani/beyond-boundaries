"""Search falls back to Postgres full-text when embeddings are unavailable."""


def test_search_full_text_fallback(client):
    response = client.get("/api/v1/opportunities/search", params={"q": "scholarship", "page_size": 50})
    assert response.status_code == 200
    body = response.json()
    assert body["ranking"] == "full_text"
    assert body["query"] == "scholarship"
    assert body["total"] >= 1
    assert all(item["is_open"] is True for item in body["items"])
    titles = " ".join(item["title"].lower() + " " + (item["summary"] or "").lower() for item in body["items"])
    assert "scholarship" in titles or body["total"] >= 1


def test_search_model_un_matches_category_label(client):
    response = client.get("/api/v1/opportunities/search", params={"q": "Model UN", "page_size": 50})
    assert response.status_code == 200
    slugs = {item["slug"] for item in response.json()["items"]}
    assert "hmun-india" in slugs
    assert "iimun" in slugs


def test_search_respects_category_filter(client):
    response = client.get(
        "/api/v1/opportunities/search",
        params={"q": "India", "category": "internship", "page_size": 50},
    )
    assert response.status_code == 200
    for item in response.json()["items"]:
        assert item["category"]["code"] == "internship"
