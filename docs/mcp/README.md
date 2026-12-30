# Beyond Boundaries MCP

The MCP server is mounted at `/api/mcp` with Streamable HTTP in stateless mode.

Public tools need no auth:

- `search_opportunities`
- `get_opportunity`
- `list_lookups`

Admin tools need `Authorization: Bearer <ADMIN_API_TOKEN>` or an admin Neon Auth JWT:

- `find_duplicates`
- `create_opportunity_draft`
- `update_opportunity`
- `publish_opportunity`
- `archive_opportunity`

## Cursor

`.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "beyond-boundaries": {
      "url": "https://beyond-boundaries-chi.vercel.app/api/mcp",
      "headers": {
        "Authorization": "Bearer ${ADMIN_API_TOKEN}"
      }
    }
  }
}
```

Leave the header out for public tools only.

## Claude Desktop

```json
{
  "mcpServers": {
    "beyond-boundaries": {
      "url": "https://beyond-boundaries-chi.vercel.app/api/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_ADMIN_API_TOKEN"
      }
    }
  }
}
```

Do not commit the token.

## Inspect

```bash
npx @modelcontextprotocol/inspector@latest --cli \
  https://beyond-boundaries-chi.vercel.app/api/mcp \
  --transport http --method tools/list
```

Call a public tool:

```bash
npx @modelcontextprotocol/inspector@latest --cli \
  http://127.0.0.1:8000/api/mcp \
  --transport http --method tools/call --tool-name list_lookups
```

Admin tool:

```bash
npx @modelcontextprotocol/inspector@latest --cli \
  http://127.0.0.1:8000/api/mcp \
  --transport http --method tools/call --tool-name find_duplicates \
  --tool-arg title=Scholarship \
  --header "Authorization: Bearer $ADMIN_API_TOKEN"
```

Preview deployments may be behind Vercel Authentication, so production or a local server is the reliable MCP URL.
