"""Deterministic identity of the code and frozen inputs covered by the scorecard."""

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIRS = ("corporate", "investment", "pages", "tools", "tests", "ai", "data")


def source_fingerprint(root=ROOT):
    digest = hashlib.sha256()
    paths = [root / "app.py"]
    for directory in SOURCE_DIRS:
        paths.extend(path for path in (root / directory).rglob("*") if path.is_file())

    for path in sorted(paths):
        relative = path.relative_to(root)
        if (
            relative.parts[:2] in (("data", "ai_runs"), ("data", "chat_logs"))
            or relative.as_posix() == "data/scorecard.json"
            or "__pycache__" in relative.parts
            or path.suffix in (".pyc", ".pyo")
            or any(part.startswith(".") for part in relative.parts)
        ):
            continue
        name = relative.as_posix().encode("utf-8")
        digest.update(len(name).to_bytes(8, "big"))
        digest.update(name)
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()
