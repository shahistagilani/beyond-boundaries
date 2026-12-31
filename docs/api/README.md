# Beyond Boundaries API examples

These curl examples match the live OpenAPI routes under `/api/v1`. They use a draft sample so they do not appear on the public site.

## Setup

```bash
export BASE_URL=https://beyond-boundaries-chi.vercel.app/api/v1
export ADMIN_API_TOKEN=...   # paste the token in your shell; never commit it
```

Local:

```bash
export BASE_URL=http://127.0.0.1:8000/api/v1
export ADMIN_API_TOKEN=dev-admin-token
```

Admin calls need a bearer token. Scripts and agents use the service token:

```bash
-H "Authorization: Bearer $ADMIN_API_TOKEN"
```

Humans sign in at `/admin` with Google through Neon Auth. The browser sends the Neon Auth JWT from `authClient.getSession()` as `Authorization: Bearer <jwt>`. After the token is verified, admin access comes from `neon_auth."user".role` for that `sub`. The JWT `role` claim is not enough. `ADMIN_EMAILS` remains an optional override. The JWT and session do not include the sign-in provider, so the API does not add a separate Google-provider check.

## Public reads

List with filters and paging:

```bash
curl -sS "$BASE_URL/opportunities?page=1&page_size=10&sort=deadline&category=scholarship"
```

Get by slug:

```bash
curl -sS "$BASE_URL/opportunities/csss"
```

Search:

```bash
curl -sS --get "$BASE_URL/opportunities/search" \
  --data-urlencode "q=fully funded exchange to America for school students"
```

Lookups:

```bash
curl -sS "$BASE_URL/lookups"
```

## Admin writes

Create the draft sample:

```bash
curl -sS -X POST "$BASE_URL/admin/opportunities" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN" \
  -H "Content-Type: application/json" \
  --data @docs/api/samples/create_opportunity.json
```

The create response includes `id`. Use that UUID for later admin calls.

List drafts:

```bash
curl -sS "$BASE_URL/admin/opportunities?status=draft&include_expired=true" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN"
```

Get by id:

```bash
curl -sS "$BASE_URL/admin/opportunities/$OPPORTUNITY_ID" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN"
```

Update:

```bash
curl -sS -X PATCH "$BASE_URL/admin/opportunities/$OPPORTUNITY_ID" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN" \
  -H "Content-Type: application/json" \
  --data @docs/api/samples/update_opportunity.json
```

Upload an image:

```bash
curl -sS -X POST "$BASE_URL/admin/opportunities/$OPPORTUNITY_ID/image" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN" \
  -F "file=@/path/to/banner.jpg" \
  -F "image_alt=Sample banner"
```

Soft delete:

```bash
curl -sS -X DELETE "$BASE_URL/admin/opportunities/$OPPORTUNITY_ID" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN"
```

Reindex embeddings:

```bash
curl -sS -X POST "$BASE_URL/admin/reindex" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN"
```

List lookup values, including inactive:

```bash
curl -sS "$BASE_URL/admin/lookups/categories" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN"
```

Lookup create example:

```bash
curl -sS -X POST "$BASE_URL/admin/lookups/categories" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"code":"sample_category","label":"Sample category","sort_order":90}'
```

Update or deactivate a lookup value with the id from the create response:

```bash
curl -sS -X PATCH "$BASE_URL/admin/lookups/categories/$LOOKUP_ID" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"label":"Sample category updated"}'

curl -sS -X DELETE "$BASE_URL/admin/lookups/categories/$LOOKUP_ID" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN"
```

## Smoke test

```bash
export BASE_URL=http://127.0.0.1:8000/api/v1
export ADMIN_API_TOKEN=dev-admin-token
scripts/api_smoke_test.sh
```

The script creates `sample-test-opportunity`, reads it through the admin API, updates it, soft-deletes it, and exits non-zero on failure.

## Semantic search setup

Production search uses Vercel AI Gateway with `openai/text-embedding-3-small`.

On Vercel Functions the OIDC token arrives as the `x-vercel-oidc-token` request header, not as a long-lived env var. The API reads that header on every request. `AI_GATEWAY_API_KEY` is used instead when set.

Owner checklist:

1. Enable AI Gateway for the Vercel team and confirm the project can spend gateway credits.
2. In the project **Settings → Security**, keep **Secure backend access with OIDC federation** enabled so deployments receive OIDC tokens.
3. Optionally set `AI_GATEWAY_API_KEY` if you prefer a gateway key over OIDC.
4. Redeploy production. The production build backfills missing embeddings after migrations. Search also backfills a small batch of missing vectors on demand.

If the gateway is unavailable, search falls back to Postgres full-text ranking.
