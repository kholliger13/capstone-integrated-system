"""Freeze the Edition B Decision Map and its dependency hashes."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from corporate.decision_map import CACHE, build_map


if __name__ == "__main__":
    grid = build_map()
    grid["built_at_utc"] = datetime.now(timezone.utc).isoformat()
    CACHE.write_text(json.dumps(grid, indent=2, allow_nan=False) + "\n")
    print(f"Decision Map saved to {CACHE.name}.")
