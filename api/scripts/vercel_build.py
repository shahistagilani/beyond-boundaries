"""Vercel backend build hook.

Migrations and seeding run only when VERCEL_ENV=production, so preview
deployments cannot change production data. If DATABASE_URL is missing, the
build continues and the API will report database=false until the owner
provisions Neon and redeploys.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> None:
    env = os.getenv("VERCEL_ENV", "")
    if env != "production":
        print(f"Skipping migrations because VERCEL_ENV={env or 'unset'} (production only).")
        return
    if not (os.getenv("DATABASE_URL_UNPOOLED") or os.getenv("DATABASE_URL")):
        print("Skipping migrations because DATABASE_URL is not set yet.")
        return
    from scripts.migrate import main as migrate

    migrate()
    from beyond_api.db import get_session_factory, reset_engine
    from beyond_api.embeddings import backfill_missing_embeddings, embeddings_configured

    if not embeddings_configured():
        print("Skipping embedding backfill because AI Gateway is not configured.")
        return
    reset_engine()
    session = get_session_factory()()
    try:
        result = backfill_missing_embeddings(session, limit=80)
        print(
            "Embedding backfill: "
            f"attempted={result['attempted']} updated={result['updated']} skipped={result['skipped']}"
        )
    finally:
        session.close()


if __name__ == "__main__":
    main()
