"""Run Alembic migrations, then idempotent seeding."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from alembic import command
from alembic.config import Config

from beyond_api.db import get_session_factory, reset_engine
from beyond_api.seed import seed_all


def main() -> None:
    reset_engine()
    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(ROOT / "alembic"))
    command.upgrade(config, "head")
    from beyond_api.agent.checkpointer import setup_checkpointer

    setup_checkpointer()
    session = get_session_factory()()
    try:
        result = seed_all(session)
        print(f"Seeded lookups and {result['opportunities']} opportunities.")
    finally:
        session.close()


if __name__ == "__main__":
    main()
