#!/usr/bin/env python3
"""Write db/seed_lookups.sql and db/seed_opportunities.sql from a seeded database."""

from __future__ import annotations

import os
from datetime import date, datetime
from pathlib import Path
from uuid import UUID

import psycopg

ROOT = Path(__file__).resolve().parents[1]
DB_URL = os.environ.get(
    "SEED_DUMP_URL",
    "postgresql://bb:bb@127.0.0.1:5432/beyond_boundaries",
)

LOOKUP_TABLES = [
    "categories",
    "statuses",
    "location_modes",
    "funding_types",
    "eligibility_bases",
]

OPPORTUNITY_COLUMNS = [
    "id",
    "slug",
    "title",
    "category_id",
    "status_id",
    "official_url",
    "created_by",
    "created_at",
    "updated_at",
    "women_only",
    "is_rolling",
    "is_verified",
    "summary",
    "description",
    "offered_by",
    "offered_by_details",
    "min_age",
    "max_age",
    "min_class",
    "max_class",
    "education_levels",
    "fields_of_study",
    "eligibility_basis_id",
    "eligibility_notes",
    "location_mode_id",
    "city",
    "country",
    "funding_type_id",
    "funding_amount",
    "funding_notes",
    "application_opens",
    "application_deadline",
    "program_start",
    "program_end",
    "timeline_notes",
    "application_url",
    "image_url",
    "image_alt",
    "tags",
    "updated_by",
    "last_verified_at",
    "deleted_at",
]


def sql_literal(value: object) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, UUID):
        return f"'{value}'"
    if isinstance(value, datetime):
        return f"'{value.isoformat()}'"
    if isinstance(value, date):
        return f"'{value.isoformat()}'"
    text = str(value).replace("'", "''")
    return f"'{text}'"


def dump_lookups(conn: psycopg.Connection) -> str:
    lines = [
        "-- Lookup seed values for Beyond Boundaries.",
        "-- Apply after db/schema.sql:",
        '--   psql "$DATABASE_URL" -f db/seed_lookups.sql',
        "-- Safe to re-run: INSERT ... ON CONFLICT (code) DO NOTHING.",
        "",
    ]
    with conn.cursor() as cur:
        for table in LOOKUP_TABLES:
            cur.execute(f"SELECT * FROM {table} ORDER BY sort_order, code")
            columns = [desc.name for desc in cur.description]
            rows = cur.fetchall()
            lines.append(f"-- {table}")
            for row in rows:
                values = ", ".join(sql_literal(value) for value in row)
                col_list = ", ".join(columns)
                lines.append(
                    f"INSERT INTO {table} ({col_list}) VALUES ({values}) ON CONFLICT (code) DO NOTHING;"
                )
            lines.append("")
    return "\n".join(lines)


def dump_opportunities(conn: psycopg.Connection) -> str:
    lines = [
        "-- Original catalogue seed for Beyond Boundaries.",
        "-- Apply after db/schema.sql and db/seed_lookups.sql:",
        '--   psql "$DATABASE_URL" -f db/seed_opportunities.sql',
        "-- Safe to re-run: INSERT ... ON CONFLICT (slug) DO NOTHING.",
        "-- search_vector is generated. embedding stays NULL until reindex.",
        "",
    ]
    col_list = ", ".join(OPPORTUNITY_COLUMNS)
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT {col_list} FROM opportunities WHERE created_by = 'seed' ORDER BY slug"
        )
        for row in cur.fetchall():
            values = ", ".join(sql_literal(value) for value in row)
            lines.append(
                f"INSERT INTO opportunities ({col_list}) VALUES ({values}) ON CONFLICT (slug) DO NOTHING;"
            )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    db_dir = ROOT / "db"
    db_dir.mkdir(exist_ok=True)
    with psycopg.connect(DB_URL) as conn:
        (db_dir / "seed_lookups.sql").write_text(dump_lookups(conn))
        (db_dir / "seed_opportunities.sql").write_text(dump_opportunities(conn))
    print(f"Wrote {db_dir / 'seed_lookups.sql'}")
    print(f"Wrote {db_dir / 'seed_opportunities.sql'}")


if __name__ == "__main__":
    main()
