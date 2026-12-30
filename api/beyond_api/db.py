"""Database engine reused across Fluid Compute invocations."""

from __future__ import annotations

import time
from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import QueuePool

from beyond_api.config import get_settings
from beyond_api.timing import add_timing

_engine: Engine | None = None
_SessionLocal: sessionmaker[Session] | None = None


def get_engine() -> Engine:
    global _engine, _SessionLocal
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(
            settings.sqlalchemy_url(pooled=True),
            poolclass=QueuePool,
            pool_size=4,
            max_overflow=4,
            pool_recycle=280,
            pool_timeout=5,
            pool_pre_ping=False,
            connect_args={"prepare_threshold": None},
        )

        @event.listens_for(_engine, "connect")
        def _on_connect(dbapi_connection, _connection_record) -> None:  # type: ignore[no-untyped-def]
            started = time.perf_counter()
            try:
                from pgvector.psycopg import register_vector

                register_vector(dbapi_connection)
            except Exception:
                pass
            add_timing("dbconnect", time.perf_counter() - started)

        @event.listens_for(_engine, "before_cursor_execute")
        def _before_query(conn, cursor, statement, parameters, context, executemany) -> None:  # type: ignore[no-untyped-def]
            context._query_started = time.perf_counter()

        @event.listens_for(_engine, "after_cursor_execute")
        def _after_query(conn, cursor, statement, parameters, context, executemany) -> None:  # type: ignore[no-untyped-def]
            started = getattr(context, "_query_started", None)
            if started is not None:
                add_timing("query", time.perf_counter() - started)

        _SessionLocal = sessionmaker(bind=_engine, autoflush=False, autocommit=False)
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    get_engine()
    assert _SessionLocal is not None
    return _SessionLocal


def get_db() -> Generator[Session, None, None]:
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()


def reset_engine() -> None:
    """Dispose the cached engine. Used by tests when the database URL changes."""
    global _engine, _SessionLocal
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _SessionLocal = None
    get_settings.cache_clear()
