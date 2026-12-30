"""Admin auth, writes, and soft delete."""


def test_create_requires_admin_token(client):
    response = client.post(
        "/api/v1/admin/opportunities",
        json={
            "slug": "no-auth",
            "title": "No auth",
            "category_code": "scholarship",
            "official_url": "https://example.com",
        },
    )
    assert response.status_code == 401


def test_create_rejects_wrong_token(client):
    response = client.post(
        "/api/v1/admin/opportunities",
        headers={"Authorization": "Bearer wrong-token"},
        json={
            "slug": "wrong-auth",
            "title": "Wrong auth",
            "category_code": "scholarship",
            "official_url": "https://example.com",
        },
    )
    assert response.status_code == 401


def test_published_list_can_sort_by_updated(client, admin_headers):
    created = client.post(
        "/api/v1/admin/opportunities",
        headers=admin_headers,
        json={
            "slug": "updated-sort-draft",
            "title": "TEST-Updated sort draft",
            "category_code": "scholarship",
            "status_code": "draft",
            "official_url": "https://example.com/updated-sort",
        },
    )
    assert created.status_code == 201, created.text
    approved = client.post(
        f"/api/v1/admin/opportunities/{created.json()['id']}/approve",
        headers=admin_headers,
    )
    assert approved.status_code == 200, approved.text
    listed = client.get(
        "/api/v1/admin/opportunities?status=published&sort=updated&page_size=5",
        headers=admin_headers,
    )
    assert listed.status_code == 200, listed.text
    assert listed.json()["items"][0]["slug"] == "updated-sort-draft"


def test_approve_publishes_and_verifies(client, admin_headers):
    created = client.post(
        "/api/v1/admin/opportunities",
        headers=admin_headers,
        json={
            "slug": "approve-me-draft",
            "title": "TEST-Approve me draft",
            "category_code": "scholarship",
            "status_code": "draft",
            "official_url": "https://example.com/approve-me",
        },
    )
    assert created.status_code == 201, created.text
    approved = client.post(
        f"/api/v1/admin/opportunities/{created.json()['id']}/approve",
        headers=admin_headers,
    )
    assert approved.status_code == 200, approved.text
    body = approved.json()
    assert body["status"]["code"] == "published"
    assert body["is_verified"] is True
    assert body["last_verified_at"]


def test_admin_create_patch_and_soft_delete(client, admin_headers):
    created = client.post(
        "/api/v1/admin/opportunities",
        headers=admin_headers,
        json={
            "slug": "test-admin-opportunity",
            "title": "TEST-Admin created opportunity",
            "category_code": "conference",
            "status_code": "published",
            "official_url": "https://example.com/admin-created",
            "summary": "Created in tests",
            "application_deadline": None,
        },
    )
    assert created.status_code == 201, created.text
    opportunity_id = created.json()["id"]
    assert created.json()["is_open"] is True

    patched = client.patch(
        f"/api/v1/admin/opportunities/{opportunity_id}",
        headers=admin_headers,
        json={"title": "TEST-Admin updated opportunity"},
    )
    assert patched.status_code == 200
    assert patched.json()["title"] == "TEST-Admin updated opportunity"

    public = client.get("/api/v1/opportunities/test-admin-opportunity")
    assert public.status_code == 200

    deleted = client.delete(f"/api/v1/admin/opportunities/{opportunity_id}", headers=admin_headers)
    assert deleted.status_code == 200
    assert deleted.json()["deleted_at"] is not None
    assert deleted.json()["is_open"] is False

    hidden = client.get("/api/v1/opportunities/test-admin-opportunity")
    assert hidden.status_code == 404

    listed = client.get("/api/v1/opportunities", params={"page_size": 100})
    slugs = {item["slug"] for item in listed.json()["items"]}
    assert "test-admin-opportunity" not in slugs

    admin_list = client.get(
        "/api/v1/admin/opportunities",
        headers=admin_headers,
        params={"include_deleted": True, "page_size": 200},
    )
    assert admin_list.status_code == 200
    admin_slugs = {item["slug"] for item in admin_list.json()["items"]}
    assert "test-admin-opportunity" in admin_slugs
