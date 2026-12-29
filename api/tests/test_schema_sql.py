"""schema.sql must stay in sync with Alembic migrations."""

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_schema_sql_matches_alembic_migrations():
    script = REPO_ROOT / "scripts" / "check_schema_sql.py"
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
