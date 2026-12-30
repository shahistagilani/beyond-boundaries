"""Admin agent auth and graph behaviour with a mocked model."""

from beyond_api.agent import graph as graph_module
from beyond_api.agent import model as model_module


EXTRACTED = {
    "slug": "sample-agent-draft",
    "title": "TEST-Sample Agent Draft",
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
    extracted["title"] = "TEST-Sample Agent Publish"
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


def test_normalise_accepts_null_booleans_and_tag_lists():
    from beyond_api.agent.normalise import normalise_extracted
    from beyond_api.schemas import OpportunityWrite

    cleaned, notes = normalise_extracted(
        {
            "slug": "daad-normalise-draft",
            "title": "DAAD scholarship",
            "category_code": "scholarship",
            "official_url": "https://www.daad.de/en/",
            "women_only": None,
            "is_rolling": None,
            "is_verified": None,
            "tags": ["cyberattack", "scholarship", "DAAD"],
            "min_age": "18",
            "application_deadline": "not-a-date",
        }
    )
    payload = OpportunityWrite.model_validate(cleaned)
    assert payload.women_only is False
    assert payload.is_rolling is False
    assert payload.tags == "cyberattack, scholarship, DAAD"
    assert payload.min_age == 18
    assert payload.application_deadline is None
    assert "women_only" in notes
    assert "tags" in notes
    assert "application_deadline" in notes


def test_agent_saves_messy_model_output(client, admin_headers, monkeypatch):
    messy = {
        "slug": "messy-agent-draft",
        "title": "Messy Agent Draft",
        "category_code": "scholarship",
        "official_url": "https://example.com/messy-agent-draft",
        "women_only": None,
        "is_rolling": None,
        "tags": ["cyberattack", "notice", "DAAD"],
        "summary": "Extracted from messy model output.",
    }
    monkeypatch.setattr(graph_module, "complete_json", lambda messages: dict(messy))
    response = client.post(
        "/api/v1/admin/agent/chat",
        headers=admin_headers,
        json={"message": "Please add this scholarship from the pasted notes about Messy Agent Draft."},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["draft"] is not None
    assert body["draft"]["status"]["code"] == "draft"
    assert body["draft"]["women_only"] is False
    assert body["draft"]["tags"] == "cyberattack, notice, DAAD"
    assert "tags" in body["dropped_fields"]
    for field in (
        "description",
        "offered_by",
        "eligibility_notes",
        "location_mode",
        "funding_type",
        "application_deadline",
        "timeline_notes",
        "application_url",
        "image_url",
        "image_alt",
    ):
        assert field in body["draft"]
    public = client.get("/api/v1/opportunities/messy-agent-draft")
    assert public.status_code == 404


def test_agent_prefers_the_official_page_over_notes(client, admin_headers, monkeypatch):
    def fake_fetch(url):
        return "Official page title: TEST-Page Scholarship. Deadline: 2027-01-15. Organiser: Page Trust."

    def fake_extract(messages):
        content = messages[-1]["content"]
        text = content if isinstance(content, str) else content[0]["text"]
        if "SECONDARY NOTES" in text:
            return {
                "slug": "test-notes-scholarship",
                "title": "TEST-Notes Scholarship",
                "category_code": "scholarship",
                "official_url": "https://example.com/test-page-scholarship",
                "summary": "Notes summary.",
                "offered_by": "Notes Trust",
                "application_deadline": "2027-06-01",
                "country": "India",
                "funding_notes": "Notes say a travel grant is included.",
            }
        return {
            "slug": "test-page-scholarship",
            "title": "TEST-Page Scholarship",
            "category_code": "scholarship",
            "official_url": "https://example.com/test-page-scholarship",
            "summary": "Page summary.",
            "offered_by": "Page Trust",
            "application_deadline": "2027-01-15",
            "country": "India",
            "funding_notes": None,
        }

    monkeypatch.setattr(graph_module, "fetch_page_text", fake_fetch)
    monkeypatch.setattr(graph_module, "complete_json", fake_extract)
    response = client.post(
        "/api/v1/admin/agent/chat",
        headers=admin_headers,
        json={
            "url": "https://example.com/test-page-scholarship",
            "message": "The title is TEST-Notes Scholarship and the deadline is 1 June 2027. A travel grant is included.",
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["draft"]["title"] == "TEST-Page Scholarship"
    assert body["draft"]["offered_by"] == "Page Trust"
    assert body["draft"]["application_deadline"] == "2027-01-15"
    assert body["draft"]["funding_notes"] == "Notes say a travel grant is included."
    assert "official page" in body["reply"].lower()
    assert "title" in body["reply"]
    assert "application_deadline" in body["reply"]

    archived = client.patch(
        f"/api/v1/admin/opportunities/{body['draft']['id']}",
        headers=admin_headers,
        json={"status_code": "archived"},
    )
    assert archived.status_code == 200


def test_agent_asks_for_text_when_page_cannot_be_read(client, admin_headers, monkeypatch):
    from beyond_api.agent.fetch import PageFetchError

    def fail_fetch(url):
        raise PageFetchError("Could not read that page.")

    monkeypatch.setattr(graph_module, "fetch_page_text", fail_fetch)
    response = client.post(
        "/api/v1/admin/agent/chat",
        headers=admin_headers,
        json={"message": "Please draft this opportunity", "url": "https://www.studyinaustralia.gov.au/"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["draft"] is None
    assert "couldn't read that page" in body["reply"]
    assert "poster" in body["reply"]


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
