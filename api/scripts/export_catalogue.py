"""Write api/data/opportunities.json from src/data/opportunities.ts."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from beyond_api.source import write_snapshot

if __name__ == "__main__":
    path = write_snapshot()
    print(f"Wrote {path}")
