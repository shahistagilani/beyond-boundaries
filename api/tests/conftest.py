"""Pytest fixtures: migrate, seed, and expose a TestClient."""

from __future__ import annotations

import os
from collections.abc import Generator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

# Always isolate tests from the local development catalogue.
os.environ["DATABASE_URL"] = "postgresql+psycopg://bb:bb@127.0.0.1:5432/beyond_boundaries_test"
os.environ["DATABASE_URL_UNPOOLED"] = os.environ["DATABASE_URL"]
os.environ["ADMIN_API_TOKEN"] = "test-admin-token"
os.environ.pop("AI_GATEWAY_API_KEY", None)
os.environ.pop("VERCEL_OIDC_TOKEN", None)

from beyond_api.config import get_settings
from beyond_api.db import get_engine, get_session_factory, reset_engine
from beyond_api.main import app
from beyond_api.seed import seed_all

API_ROOT = os.path.dirname(os.path.dirname(__file__))


def _ensure_test_database() -> None:
    admin_url = "postgresql+psycopg://bb:bb@127.0.0.1:5432/postgres"
    from sqlalchemy import create_engine

    engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")
    with engine.connect() as connection:
        exists = connection.execute(
            text("SELECT 1 FROM pg_database WHERE datname = 'beyond_boundaries_test'")
        ).scalar()
        if not exists:
            connection.execute(text("CREATE DATABASE beyond_boundaries_test OWNER bb"))
    engine.dispose()
    test_engine = create_engine(os.environ["DATABASE_URL"])
    with test_engine.connect() as connection:
        connection.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
        connection.execute(text("DROP SCHEMA IF EXISTS langgraph CASCADE"))
        connection.execute(text("DROP SCHEMA IF EXISTS neon_auth CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
        connection.execute(text("CREATE SCHEMA neon_auth"))
        connection.execute(
            text(
                '''
                CREATE TABLE neon_auth."user" (
                    id uuid PRIMARY KEY,
                    name text NOT NULL,
                    email text NOT NULL UNIQUE,
                    "emailVerified" boolean NOT NULL DEFAULT false,
                    role text,
                    banned boolean
                )
                '''
            )
        )
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS pgcrypto"))
        connection.commit()
    test_engine.dispose()


@pytest.fixture(scope="session", autouse=True)
def prepared_database() -> Generator[None, None, None]:
    _ensure_test_database()
    get_settings.cache_clear()
    reset_engine()
    config = Config(os.path.join(API_ROOT, "alembic.ini"))
    config.set_main_option("script_location", os.path.join(API_ROOT, "alembic"))
    command.upgrade(config, "head")
    from beyond_api.agent.checkpointer import reset_setup_flag, setup_checkpointer

    reset_setup_flag()
    setup_checkpointer()
    session = get_session_factory()()
    try:
        seed_all(session)
        from beyond_api.catalogue import ensure_official_url_unique_index

        ensure_official_url_unique_index(session)
    finally:
        session.close()
    yield
    reset_engine()


@pytest.fixture(autouse=True)
def _reset_limits() -> Generator[None, None, None]:
    from beyond_api.rate_limit import reset_rate_limits

    reset_rate_limits()
    yield
    reset_rate_limits()


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def admin_headers() -> dict[str, str]:
    return {"Authorization": "Bearer test-admin-token"}


@pytest.fixture
def db_session():
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()
