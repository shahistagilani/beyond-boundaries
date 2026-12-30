"""Idempotent LangGraph checkpoint tables in the langgraph schema."""

from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Iterator
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import psycopg
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg.rows import dict_row

from beyond_api.config import get_settings

SCHEMA = "langgraph"
_SETUP_DONE = False


def checkpoint_conninfo() -> str:
    settings = get_settings()
    raw = settings.database_url_unpooled or settings.database_url
    if not raw:
        raw = "postgresql://bb:bb@127.0.0.1:5432/beyond_boundaries"
    if raw.startswith("postgresql+psycopg://"):
        raw = "postgresql://" + raw[len("postgresql+psycopg://") :]
    if raw.startswith("postgres://"):
        raw = "postgresql://" + raw[len("postgres://") :]
    parsed = urlparse(raw)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["options"] = f"-csearch_path={SCHEMA}"
    return urlunparse(parsed._replace(query=urlencode(query)))


def setup_checkpointer() -> None:
    """Create the langgraph schema and checkpoint tables. Safe to run repeatedly."""
    global _SETUP_DONE
    admin_url = checkpoint_conninfo().split("?")[0]
    # Create the schema on a connection that is not limited to that search path.
    settings = get_settings()
    raw = settings.database_url_unpooled or settings.database_url or admin_url
    if raw.startswith("postgresql+psycopg://"):
        raw = "postgresql://" + raw[len("postgresql+psycopg://") :]
    with psycopg.connect(raw, autocommit=True) as conn:
        conn.execute(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")
        conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {SCHEMA}.agent_threads (
                thread_id TEXT PRIMARY KEY,
                owner TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )
    with psycopg.connect(
        checkpoint_conninfo(),
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,
    ) as conn:
        PostgresSaver(conn).setup()
    _SETUP_DONE = True


def ensure_checkpointer() -> None:
    if not _SETUP_DONE:
        setup_checkpointer()


@contextmanager
def open_checkpointer() -> Iterator[PostgresSaver]:
    ensure_checkpointer()
    with psycopg.connect(
        checkpoint_conninfo(),
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,
    ) as conn:
        yield PostgresSaver(conn)


def remember_thread(thread_id: str, owner: str) -> None:
    ensure_checkpointer()
    settings = get_settings()
    raw = settings.database_url_unpooled or settings.database_url or "postgresql://bb:bb@127.0.0.1:5432/beyond_boundaries"
    if raw.startswith("postgresql+psycopg://"):
        raw = "postgresql://" + raw[len("postgresql+psycopg://") :]
    with psycopg.connect(raw, autocommit=True) as conn:
        conn.execute(
            f"""
            INSERT INTO {SCHEMA}.agent_threads (thread_id, owner)
            VALUES (%s, %s)
            ON CONFLICT (thread_id) DO NOTHING
            """,
            (thread_id, owner),
        )


def thread_owner(thread_id: str) -> str | None:
    ensure_checkpointer()
    settings = get_settings()
    raw = settings.database_url_unpooled or settings.database_url or "postgresql://bb:bb@127.0.0.1:5432/beyond_boundaries"
    if raw.startswith("postgresql+psycopg://"):
        raw = "postgresql://" + raw[len("postgresql+psycopg://") :]
    with psycopg.connect(raw, autocommit=True) as conn:
        row = conn.execute(
            f"SELECT owner FROM {SCHEMA}.agent_threads WHERE thread_id = %s",
            (thread_id,),
        ).fetchone()
    return row[0] if row else None


def reset_setup_flag() -> None:
    global _SETUP_DONE
    _SETUP_DONE = False


# Imported by tests that want the env var visible without using it directly.
_ = os.getenv
