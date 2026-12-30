"""Admin agent auth and graph behaviour with a mocked model."""

from beyond_api.agent import graph as graph_module
from beyond_api.agent import model as model_module


EXTRACTED = {
    "slug": "sample-agent-draft",
    "title": "Sample Agent Draft",
    "category_code": "scholarship",
    "status_code": "draft",
    "official_url": "https://example.com/sample-agent-draft",
    "summary": "A mocked extraction.",
    "country": "India",
}


def test_agent_chat_requires_admin(client):
    response = client.post("/api/v1/admin/agent/chat", json={"message": "hello"})
    assert response.status_code == 401


def test_agent_creates_draft_and_waits(client, admin_headers, monkeypatch):
    monkeypatch.setattr(model_module, "complete_json", lambda messages: dict(EXTRACTED))
    monkeypatch.setattr(graph_module, "complete_json", lambda messages: dict(EXTRACTED))
    response = client.post(
        "/api/v1/admin/agent/chat",
        headers=admin_headers,
        json={"message": "Please add this scholarship from the pasted notes about Sample Agent Draft."},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["waiting_for_confirmation"] is True
    assert body["draft"]["status"]["code"] == "draft"
    assert body["draft"]["slug"] == "sample-agent-draft"
    assert body["thread_id"].startswith("service:")

    confirm = client.post(
        "/api/v1/admin/agent/chat",
        headers=admin_headers,
        json={"thread_id": body["thread_id"], "action": "save_draft", "message": "save draft"},
    )
    assert confirm.status_code == 200, confirm.text
    saved = confirm.json()
    assert saved["waiting_for_confirmation"] is False
    assert saved["draft"]["status"]["code"] == "draft"

    public = client.get("/api/v1/opportunities/sample-agent-draft")
    assert public.status_code == 404


def test_agent_does_not_publish_from_chat(client, admin_headers, monkeypatch):
    extracted = dict(EXTRACTED)
    extracted["slug"] = "sample-agent-publish"
    extracted["title"] = "Sample Agent Publish"
    extracted["official_url"] = "https://example.com/sample-agent-publish"
    monkeypatch.setattr(graph_module, "complete_json", lambda messages: dict(extracted))
    created = client.post(
        "/api/v1/admin/agent/chat",
        headers=admin_headers,
        json={"message": "Add Sample Agent Publish from these notes."},
    )
    assert created.status_code == 200, created.text
    thread_id = created.json()["thread_id"]
    refused = client.post(
        "/api/v1/admin/agent/chat",
        headers=admin_headers,
        json={"thread_id": thread_id, "action": "publish", "message": "publish"},
    )
    assert refused.status_code == 200, refused.text
    assert refused.json()["draft"]["status"]["code"] == "draft"
    public = client.get("/api/v1/opportunities/sample-agent-publish")
    assert public.status_code == 404


def test_agent_thread_is_scoped(client, admin_headers, monkeypatch):
    monkeypatch.setattr(graph_module, "complete_json", lambda messages: dict(EXTRACTED))
    created = client.post(
        "/api/v1/admin/agent/chat",
        headers=admin_headers,
        json={"message": "what can you do?"},
    )
    # A help turn still creates a thread owned by service.
    thread_id = created.json()["thread_id"]
    other = client.post(
        "/api/v1/admin/agent/chat",
        headers={"Authorization": "Bearer wrong"},
        json={"thread_id": thread_id, "message": "search scholarship"},
    )
    assert other.status_code == 401
