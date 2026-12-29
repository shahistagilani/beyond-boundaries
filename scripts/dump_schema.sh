#!/usr/bin/env bash
# Rebuild db/schema.sql from a fresh database migrated with Alembic.
# Run this whenever a migration is added.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DUMP_DB="${SCHEMA_DUMP_DB:-beyond_boundaries_schema_dump}"
PGHOST="${PGHOST:-127.0.0.1}"
PGUSER="${PGUSER:-bb}"
PGPASSWORD="${PGPASSWORD:-bb}"
export PGPASSWORD

PYTHON="${PYTHON:-$ROOT/.venv/bin/python}"
if [[ ! -x "$PYTHON" ]]; then
  PYTHON="$(command -v python3)"
fi

admin_psql() {
  psql -h "$PGHOST" -U "$PGUSER" -d postgres -v ON_ERROR_STOP=1 "$@"
}

admin_psql -c "DROP DATABASE IF EXISTS ${DUMP_DB};"
admin_psql -c "CREATE DATABASE ${DUMP_DB} OWNER ${PGUSER};"
psql -h "$PGHOST" -U "$PGUSER" -d "$DUMP_DB" -v ON_ERROR_STOP=1 \
  -c "CREATE EXTENSION IF NOT EXISTS vector; CREATE EXTENSION IF NOT EXISTS pgcrypto;"

export DATABASE_URL="postgresql+psycopg://${PGUSER}:${PGPASSWORD}@${PGHOST}:5432/${DUMP_DB}"
export DATABASE_URL_UNPOOLED="$DATABASE_URL"

(
  cd "$ROOT/api"
  "$PYTHON" - <<'PY'
from alembic import command
from alembic.config import Config
from pathlib import Path
root = Path('.').resolve()
config = Config(str(root / 'alembic.ini'))
config.set_main_option('script_location', str(root / 'alembic'))
command.upgrade(config, 'head')
PY
)

mkdir -p "$ROOT/db"
RAW="$(mktemp)"
pg_dump -h "$PGHOST" -U "$PGUSER" -d "$DUMP_DB" \
  --schema-only --no-owner --no-privileges \
  --exclude-table=alembic_version \
  > "$RAW"

"$PYTHON" "$ROOT/scripts/tidy_schema_sql.py" "$RAW" "$ROOT/db/schema.sql"
rm -f "$RAW"
admin_psql -c "DROP DATABASE IF EXISTS ${DUMP_DB};"
echo "Wrote $ROOT/db/schema.sql"
