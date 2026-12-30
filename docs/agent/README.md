# Admin agent

The admin agent is a LangGraph workflow inside the FastAPI app. Each chat message is one serverless request. Conversation state lives in Postgres checkpoint tables in the `langgraph` schema.

## What it does

1. Accepts pasted text, a link, or a poster photo.
2. Fetches link content on the server.
3. Extracts opportunity fields with the configured model.
4. Checks duplicates with the same matcher MCP uses.
5. Creates a **draft**.
6. Stops and asks the admin to save the draft or open it for editing.

It also understands short commands: `search …`, `archive <slug>`, and `update <field> to <value>`.

The agent always leaves the listing as a draft. Approve and publish happens on `/admin`, which sets status to published, `is_verified` to true, and `last_verified_at` to now.

## Auth

Every agent endpoint requires the same admin bearer token as the admin API: a Neon Auth admin JWT, or `ADMIN_API_TOKEN`. Threads are stored against the admin email, or `service` for the service token.

- `POST /api/v1/admin/agent/chat`
- `POST /api/v1/admin/agent/chat-with-photo`
- `POST /api/v1/admin/agent/photo`

The UI is at `/admin/agent`. The review queue is at `/admin`.

## Model

Calls go to Vercel AI Gateway with the request OIDC token, or `AI_GATEWAY_API_KEY` if set.

| Variable | Purpose |
| --- | --- |
| `AGENT_MODEL` | Defaults to `google/gemini-2.5-flash` |
| `AI_GATEWAY_API_KEY` | Optional. Otherwise the deployment OIDC token is used |
| `LANGSMITH_API_KEY` | Optional. Tracing stays off when this is unset |
| `DATABASE_URL` | Checkpoint reads and writes |
| `DATABASE_URL_UNPOOLED` | Preferred for checkpoint setup |
| `BLOB_READ_WRITE_TOKEN` | Stores poster photos when configured |

## Setup

Production builds run `setup_checkpointer()` after Alembic. The setup creates schema `langgraph` and the checkpoint tables if they are missing. Alembic ignores that schema.

The first agent request also runs the same idempotent setup, so a preview can create the tables if production has not been rebuilt yet.

## Example

```bash
export BASE_URL=http://127.0.0.1:8000
export ADMIN_API_TOKEN=dev-admin-token

curl -sS "$BASE_URL/api/v1/admin/agent/chat" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message":"Add this scholarship","url":"https://example.com/opportunity"}'
```

The response includes `thread_id`, the draft, duplicate warnings, and `waiting_for_confirmation`. Confirm with:

```bash
curl -sS "$BASE_URL/api/v1/admin/agent/chat" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"thread_id":"THREAD","action":"save_draft","message":"save draft"}'
```

Publishing is not available from chat. Open the draft on `/admin` and use Approve & publish.
