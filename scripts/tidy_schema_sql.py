#!/usr/bin/env python3
"""Turn a pg_dump schema file into the checked-in db/schema.sql."""

from __future__ import annotations

import re
import sys
from pathlib import Path

HEADER = """\
-- Beyond Boundaries catalogue schema.
--
-- This file is the plain-SQL snapshot of the Postgres schema created by the
-- Alembic migrations in api/alembic/versions. It can recreate the database
-- without Alembic.
--
-- Apply:
--   psql "$DATABASE_URL" -f db/schema.sql
--
-- Then seed lookups and the original catalogue if needed:
--   psql "$DATABASE_URL" -f db/seed_lookups.sql
--   psql "$DATABASE_URL" -f db/seed_opportunities.sql
--
-- Regenerating:
--   scripts/dump_schema.sh
--
-- schema.sql must be regenerated whenever a migration is added.
-- Alembic remains the source of truth for application deploys.

"""


def tidy(raw: str) -> str:
    lines: list[str] = []
    for line in raw.splitlines():
        stripped = line.strip()
        if stripped.startswith("\\restrict") or stripped.startswith("\\unrestrict"):
            continue
        if stripped.startswith("-- Dumped from database version"):
            continue
        if stripped.startswith("-- Dumped by pg_dump version"):
            continue
        if stripped.startswith("SET ") or stripped.startswith("SELECT pg_catalog.set_config"):
            continue
        lines.append(line)

    body = "\n".join(lines).strip() + "\n"
    body = re.sub(r"^CREATE TABLE public\.", "CREATE TABLE IF NOT EXISTS public.", body, flags=re.M)
    body = re.sub(r"^CREATE INDEX ", "CREATE INDEX IF NOT EXISTS ", body, flags=re.M)
    body = re.sub(r"^CREATE UNIQUE INDEX ", "CREATE UNIQUE INDEX IF NOT EXISTS ", body, flags=re.M)
    body = _wrap_constraints(body)
    body = re.sub(r"\n{3,}", "\n\n", body)
    return HEADER + body


def _wrap_constraints(sql: str) -> str:
    pattern = re.compile(
        r"^ALTER TABLE ONLY public\.\w+\n    ADD CONSTRAINT (\w+) .*;\n",
        flags=re.M,
    )

    def replacer(match: re.Match[str]) -> str:
        statement = match.group(0).rstrip()
        constraint = match.group(1)
        return (
            "DO $$\nBEGIN\n"
            f"    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = '{constraint}') THEN\n    "
            + statement.replace("\n", "\n    ")
            + "\n    END IF;\nEND $$;\n"
        )

    return pattern.sub(replacer, sql)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: tidy_schema_sql.py INPUT OUTPUT")
    source = Path(sys.argv[1]).read_text()
    Path(sys.argv[2]).write_text(tidy(source))


if __name__ == "__main__":
    main()
