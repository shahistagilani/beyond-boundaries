# Beyond Boundaries

Beyond Boundaries is a public guide to learning opportunities for high school and university students in India, roughly ages 14 to 25.

It lists scholarships, grants, exchanges, fellowships, conferences, Model UN, internships and externships, and always links to the organiser's official page. Deadlines and amounts appear only when an official source confirmed them. Otherwise the listing says **Check official site**.

The site is a Vite + React frontend and a FastAPI API, backed by Postgres. Public pages read from `/api/v1`. There are no student accounts, bookmarks, or saved lists.

## Run locally

Start Postgres with pgvector, then:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r api/requirements.txt
export DATABASE_URL=postgresql+psycopg://bb:bb@127.0.0.1:5432/beyond_boundaries
export DATABASE_URL_UNPOOLED="$DATABASE_URL"
export ADMIN_API_TOKEN=dev-admin-token
python api/scripts/migrate.py

# terminal 1
cd api && ../.venv/bin/uvicorn index:app --reload --port 8000

# terminal 2
npm install
npm run dev
```

Vite proxies `/api` to `http://127.0.0.1:8000`.

API docs: [http://127.0.0.1:8000/api/docs](http://127.0.0.1:8000/api/docs)

## Tests

```bash
cd api && ../.venv/bin/python -m pytest
python scripts/check_schema_sql.py
```

Tests use a local database named `beyond_boundaries_test`. The schema check applies `db/schema.sql` to a fresh database and compares it with a database migrated by Alembic.

Any row created for a test must have a title starting with `TEST-`, and it must be archived or cleaned up afterwards. See `docs/testing.md`.

## Build

```bash
npm run build
```

## Schema

Lookup tables, each with `id`, `code` (unique), `label`, `sort_order`, `is_active`:

- `categories` (also `description`, `icon`)
- `statuses`: draft, published, closed, archived
- `location_modes`: online, in_person, hybrid
- `funding_types`: fully_funded, partial, stipend, free, paid
- `eligibility_bases`: merit, need, merit_and_need, open

`opportunities` stores one row per listing. Required fields: `id`, `slug`, `title`, `category_id`, `status_id`, `official_url`, `created_by`, `created_at`, `updated_at`, plus boolean flags `women_only`, `is_rolling`, `is_verified`. Everything else is nullable, including `application_deadline` (null means check the official site). Search uses a generated `search_vector` and a nullable pgvector `embedding`. Soft delete uses `deleted_at`. There are no database enums, array columns, or join tables.

The same schema is checked in as plain SQL so it can be recreated without Alembic:

```bash
psql "$DATABASE_URL" -f db/schema.sql
psql "$DATABASE_URL" -f db/seed_lookups.sql
psql "$DATABASE_URL" -f db/seed_opportunities.sql
```

`db/schema.sql` is generated from a database migrated with Alembic. **Regenerate it whenever a migration is added:**

```bash
scripts/dump_schema.sh
python scripts/dump_seeds.py
python scripts/check_schema_sql.py
```

Alembic remains the source of truth for application deploys.

## Public lifecycle

There is no cron job. Public list, detail, and search endpoints return only **active** opportunities:

- `status = published`
- `deleted_at IS NULL`
- `is_rolling = true` OR `application_deadline IS NULL` OR `application_deadline >= today` in **Asia/Kolkata**

Expired listings disappear from the public site automatically. Each opportunity response includes a computed `is_open` boolean.

## API

Versioned under `/api/v1`. OpenAPI docs are at `/api/docs`.

Public:

- `GET /api/v1/lookups`
- `GET /api/v1/opportunities` — paging, sort by deadline or title, filters for category, location mode, funding type, women_only, age, class
- `GET /api/v1/opportunities/{slug}`
- `GET /api/v1/opportunities/search?q=...` — structured filters, then vector ranking; falls back to Postgres full-text search

Admin (`Authorization: Bearer <jwt or ADMIN_API_TOKEN>`). Humans sign in at `/admin` with Google through Neon Auth. The service token remains for scripts and MCP:



- `GET /api/v1/admin/opportunities` — can see drafts and expired rows; `status`, `include_expired`, `include_deleted`
- `GET /api/v1/admin/opportunities/{id}`
- `POST /api/v1/admin/opportunities`
- `PATCH /api/v1/admin/opportunities/{id}`
- `DELETE /api/v1/admin/opportunities/{id}` — soft delete
- `POST /api/v1/admin/opportunities/{id}/image` — upload to Vercel Blob
- lookup CRUD under `/api/v1/admin/lookups/{table}`
- `POST /api/v1/admin/reindex`

MCP tools are at `/api/mcp`. See `docs/mcp/README.md`. Humans manage listings at `/admin`. The admin agent chat is at `/admin/agent`. See `docs/agent/README.md`.

Example:

```bash
curl -X POST "$SITE/api/v1/admin/opportunities" \
  -H "Authorization: Bearer $ADMIN_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"slug":"example","title":"Example","category_code":"scholarship","status_code":"published","official_url":"https://example.com"}'
```

## Environment variables

| Name | Purpose |
| --- | --- |
| `DATABASE_URL` | Pooled Postgres URL used by the API |
| `DATABASE_URL_UNPOOLED` | Direct Postgres URL used by migrations |
| `ADMIN_API_TOKEN` | Service bearer token for scripts, MCP, and agents |
| `NEON_AUTH_BASE_URL` | Neon Auth base URL used to verify admin JWTs |
| `NEON_AUTH_JWKS_URL` | JWKS URL for EdDSA token verification |
| `VITE_NEON_AUTH_URL` | Public Neon Auth URL for the `/admin` sign-in UI |
| `ADMIN_EMAILS` | Optional comma-separated emails treated as admin |
| `BLOB_READ_WRITE_TOKEN` | Vercel Blob uploads |
| `AI_GATEWAY_API_KEY` | Optional AI Gateway key |
| `VERCEL_OIDC_TOKEN` | Used automatically on Vercel if no gateway key is set |
| `EMBEDDING_MODEL` | Defaults to `openai/text-embedding-3-small` |
| `AGENT_MODEL` | Admin agent model. Defaults to `google/gemini-2.5-flash` |
| `LANGSMITH_API_KEY` | Optional LangSmith tracing for the admin agent |

The API uses the pooled URL, `NullPool`, and disables prepared-statement caching for PgBouncer.

## Migrations and seeding

`python api/scripts/migrate.py` runs Alembic, then idempotently seeds lookups and the current catalogue from `src/data/opportunities.ts` (or `api/data/opportunities.json` when the TypeScript source is not in the backend bundle). The equivalent plain-SQL seeds are `db/seed_lookups.sql` and `db/seed_opportunities.sql`.

On Vercel, the backend build runs `api/scripts/vercel_build.py`. Migrations and seeding run **only when `VERCEL_ENV=production`**, so preview deployments cannot change production data. If `DATABASE_URL` is not set yet, the production build skips migration and the API reports `database: false` until Neon is connected and the project is redeployed.

Refresh the JSON snapshot after editing the TypeScript catalogue:

```bash
python api/scripts/export_catalogue.py
```

## Embeddings

Create and update try to embed title, summary, description, organiser, eligibility, funding, location, and tags through Vercel AI Gateway. Failures never block a save. If the gateway is not configured, search uses full-text ranking. When embeddings are available, search uses hybrid ranking: 70% vector similarity and 30% keyword rank.

On Vercel Functions the OIDC token is sent as the `x-vercel-oidc-token` request header. The API reads that header on every request. `AI_GATEWAY_API_KEY` is used when set. Production builds backfill missing embeddings after migrations, and search can backfill a small batch of missing vectors.

The owner needs to enable AI Gateway for the team, keep OIDC federation enabled in project Security settings, and redeploy. See `docs/api/README.md` for curl examples.

## Add an opportunity

Use the admin API, or edit `src/data/opportunities.ts` and re-run migrate/seed for the original catalogue rows. Keep `deadline` / `application_deadline` null when a date is not confirmed.

## Owner setup still needed if not already done

1. Connect Neon from the Vercel Marketplace so `DATABASE_URL` and `DATABASE_URL_UNPOOLED` exist.
2. Connect Vercel Blob so `BLOB_READ_WRITE_TOKEN` exists.
3. Set `ADMIN_API_TOKEN` in Vercel project settings.
4. Enable AI Gateway for the team and keep OIDC federation enabled so semantic search can run.
5. Redeploy production after those variables exist so the production-only migration and embedding backfill can run.
