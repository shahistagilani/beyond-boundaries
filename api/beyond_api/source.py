"""Load catalogue rows from src/data/opportunities.ts, with a JSON snapshot fallback."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[2]
TS_PATH = REPO_ROOT / "src" / "data" / "opportunities.ts"
JSON_PATH = PACKAGE_ROOT / "data" / "opportunities.json"


def load_catalogue() -> dict[str, Any]:
    if TS_PATH.exists():
        try:
            return _load_from_typescript()
        except (FileNotFoundError, subprocess.CalledProcessError, json.JSONDecodeError):
            if JSON_PATH.exists():
                return json.loads(JSON_PATH.read_text())
            raise
    if JSON_PATH.exists():
        return json.loads(JSON_PATH.read_text())
    raise FileNotFoundError("Catalogue source not found in TypeScript or JSON snapshot.")


def _load_from_typescript() -> dict[str, Any]:
    script = """
import { opportunities, LAST_CATALOGUE_CHECK, categoryLabels } from './src/data/opportunities.ts';
process.stdout.write(JSON.stringify({ opportunities, LAST_CATALOGUE_CHECK, categoryLabels }));
"""
    result = subprocess.run(
        ["node", "--experimental-strip-types", "--input-type=module", "-e", script],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def write_snapshot() -> Path:
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = _load_from_typescript()
    JSON_PATH.write_text(json.dumps(payload, indent=2) + "\n")
    return JSON_PATH
