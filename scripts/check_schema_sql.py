#!/usr/bin/env python3
"""Verify db/schema.sql matches a database migrated with Alembic."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API_ROOT = ROOT / "api"
SCHEMA_SQL = ROOT / "db" / "schema.sql"

PGHOST = os.environ.get("PGHOST", "127.0.0.1")
PGUSER = os.environ.get("PGUSER", "bb")
PGPASSWORD = os.environ.get("PGPASSWORD", "bb")
ALEMBIC_DB = os.environ.get("SCHEMA_CHECK_ALEMBIC_DB", "beyond_boundaries_schema_alembic")
SQL_DB = os.environ.get("SCHEMA_CHECK_SQL_DB", "beyond_boundaries_schema_sql")


def env() -> dict[str, str]:
    merged = os.environ.copy()
    merged["PGPASSWORD"] = PGPASSWORD
    return merged


def psql(database: str, *args: str, input_sql: str | None = None) -> None:
    command = ["psql", "-h", PGHOST, "-U", PGUSER, "-d", database, "-v", "ON_ERROR_STOP=1", *args]
    subprocess.run(command, check=True, env=env(), input=input_sql, text=True)


def recreate_database(name: str) -> None:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {name};")
    psql("postgres", "-c", f"CREATE DATABASE {name} OWNER {PGUSER};")
    psql(name, "-c", "CREATE EXTENSION IF NOT EXISTS vector; CREATE EXTENSION IF NOT EXISTS pgcrypto;")


def migrate(database: str) -> None:
    python = ROOT / ".venv" / "bin" / "python"
    executable = str(python if python.exists() else sys.executable)
    env_vars = env()
    url = f"postgresql+psycopg://{PGUSER}:{PGPASSWORD}@{PGHOST}:5432/{database}"
    env_vars["DATABASE_URL"] = url
    env_vars["DATABASE_URL_UNPOOLED"] = url
    subprocess.run(
        [
            executable,
            "-c",
            (
                "from alembic import command; from alembic.config import Config; "
                "from pathlib import Path; root = Path('.').resolve(); "
                "config = Config(str(root / 'alembic.ini')); "
                "config.set_main_option('script_location', str(root / 'alembic')); "
                "command.upgrade(config, 'head')"
            ),
        ],
        check=True,
        cwd=API_ROOT,
        env=env_vars,
    )


def dump_schema(database: str) -> str:
    result = subprocess.run(
        [
            "pg_dump",
            "-h",
            PGHOST,
            "-U",
            PGUSER,
            "-d",
            database,
            "--schema-only",
            "--no-owner",
            "--no-privileges",
            "--exclude-table=alembic_version",
        ],
        check=True,
        env=env(),
        capture_output=True,
        text=True,
    )
    return normalize_dump(result.stdout)


def normalize_dump(dump: str) -> str:
    lines = []
    for line in dump.splitlines():
        stripped = line.strip()
        if stripped.startswith("\\restrict") or stripped.startswith("\\unrestrict"):
            continue
        if stripped.startswith("-- Dumped "):
            continue
        if stripped.startswith("SET ") or stripped.startswith("SELECT pg_catalog.set_config"):
            continue
        lines.append(line.rstrip())
    return "\n".join(lines).strip() + "\n"


def main() -> None:
    if not SCHEMA_SQL.exists():
        raise SystemExit(f"missing {SCHEMA_SQL}")
    recreate_database(ALEMBIC_DB)
    recreate_database(SQL_DB)
    migrate(ALEMBIC_DB)
    psql(SQL_DB, "-f", str(SCHEMA_SQL))
    alembic_dump = dump_schema(ALEMBIC_DB)
    sql_dump = dump_schema(SQL_DB)
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {ALEMBIC_DB};")
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {SQL_DB};")
    if alembic_dump != sql_dump:
        diff_path = Path("/tmp/schema_sql_mismatch.diff")
        import difflib

        diff = difflib.unified_diff(
            alembic_dump.splitlines(),
            sql_dump.splitlines(),
            fromfile="alembic",
            tofile="schema.sql",
            lineterm="",
        )
        diff_path.write_text("\n".join(diff) + "\n")
        raise SystemExit(f"db/schema.sql does not match Alembic. Diff written to {diff_path}")
    print("db/schema.sql matches the Alembic migrations.")


if __name__ == "__main__":
    main()
