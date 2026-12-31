"""Public read endpoints."""


def test_health(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["database"] is True


def test_lookups(client):
    response = client.get("/api/v1/lookups")
    assert response.status_code == 200
    body = response.json()
    codes = {item["code"] for item in body["categories"]}
    assert "scholarship" in codes
    assert "mun" in codes
    assert {item["code"] for item in body["statuses"]} >= {"draft", "published", "closed", "archived"}


def test_list_opportunities(client):
    response = client.get("/api/v1/opportunities", params={"page_size": 100})
    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 1
    assert body["items"]
    first = body["items"][0]
    assert first["status"]["code"] == "published"
    assert "deleted_at" not in first
    assert "created_by" not in first
    assert "updated_by" not in first
    assert first["is_open"] is True
    assert "official_url" in first


def test_get_opportunity_by_slug(client):
    response = client.get("/api/v1/opportunities/csss")
    assert response.status_code == 200
    body = response.json()
    assert body["slug"] == "csss"
    assert body["official_url"].startswith("https://")
    assert body["is_open"] is True


def test_unknown_slug_is_404(client):
    response = client.get("/api/v1/opportunities/does-not-exist")
    assert response.status_code == 404


def test_sitemap_includes_guide(client):
    response = client.get("/sitemap.xml")
    assert response.status_code == 200
    assert "/guide" in response.text
    assert "/privacy" in response.text


def test_docs_are_exposed(client):
    response = client.get("/api/docs")
    assert response.status_code == 200
    openapi = client.get("/api/openapi.json")
    assert openapi.status_code == 200
    paths = openapi.json()["paths"]
    assert "/api/v1/opportunities" in paths
    assert "/api/v1/opportunities/search" in paths
