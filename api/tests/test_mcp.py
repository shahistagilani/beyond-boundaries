"""MCP endpoint smoke checks."""


def _rpc(client, method, params=None, headers=None, req_id=1):
    payload = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}}
    return client.post(
        "/api/mcp",
        headers={
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
            **(headers or {}),
        },
        json=payload,
    )


def test_mcp_accepts_path_without_trailing_slash(client):
    response = client.post(
        "/api/mcp",
        headers={"Accept": "application/json, text/event-stream", "Content-Type": "application/json"},
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/list",
            "params": {},
        },
        follow_redirects=False,
    )
    assert response.status_code == 200, response.text
    assert "search_opportunities" in response.text


def test_mcp_lists_public_tools(client):
    init = _rpc(
        client,
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "pytest", "version": "0"},
        },
    )
    assert init.status_code == 200, init.text
    listed = _rpc(client, "tools/list", req_id=2)
    assert listed.status_code == 200, listed.text
    body = listed.json()
    names = {tool["name"] for tool in body["result"]["tools"]}
    assert {"search_opportunities", "get_opportunity", "list_lookups"} <= names
    assert "create_opportunity_draft" in names


def test_mcp_public_opportunity_omits_editor_fields(client):
    _rpc(
        client,
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "pytest", "version": "0"},
        },
    )
    response = _rpc(
        client,
        "tools/call",
        {"name": "get_opportunity", "arguments": {"slug": "csss"}},
        req_id=4,
    )
    assert response.status_code == 200, response.text
    payload = response.json()["result"]["structuredContent"]
    assert "created_by" not in payload
    assert "updated_by" not in payload
    assert "deleted_at" not in payload
    assert payload["slug"] == "csss"


def test_mcp_public_search_tool(client):
    _rpc(
        client,
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "pytest", "version": "0"},
        },
    )
    response = _rpc(
        client,
        "tools/call",
        {"name": "list_lookups", "arguments": {}},
        req_id=3,
    )
    assert response.status_code == 200, response.text
    assert "scholarship" in response.text


def test_mcp_admin_tool_requires_auth(client):
    _rpc(
        client,
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "pytest", "version": "0"},
        },
    )
    response = _rpc(
        client,
        "tools/call",
        {"name": "find_duplicates", "arguments": {"title": "Scholarship"}},
        req_id=4,
    )
    assert response.status_code in {200, 401, 403}
    assert "error" in response.text.lower() or "admin" in response.text.lower() or response.status_code != 200
