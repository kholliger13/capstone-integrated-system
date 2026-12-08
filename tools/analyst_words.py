"""Read Kayla Holliger's attributed text from its authoritative source."""

from pathlib import Path
import re

SOURCE = "docs/kayla-authored-decisions.md"


def analyst_sections(root: Path) -> dict[int, str]:
    parts = re.split(r"^## ([1-5])\. [^\n]+\n", (root / SOURCE).read_text(), flags=re.M)
    return {int(number): body.strip() for number, body in zip(parts[1::2], parts[2::2], strict=True)}
