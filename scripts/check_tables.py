#!/usr/bin/env python3
"""Fail the build on a markdown table whose rows don't match their header.

WHY THIS EXISTS
---------------
Markdown tables fail *silently*. A row with an extra cell doesn't error — the renderer
drops the overflow or mangles the row, and the reader never learns that a column of
advice went missing. Three such rows shipped in Phase 6, including a "Fix" column that
existed on exactly one row of a two-column table, so its guidance simply vanished from
the portal.

The subtle one: a literal pipe inside a code span (`curl | bash`) splits the cell. It
looks perfectly fine in the source and breaks in the render. It must be escaped: `\\|`.

Usage:  python scripts/check_tables.py
Exit:   0 = clean, 1 = a table row is malformed
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# Count only UNESCAPED pipes — `a \| b` is one cell containing a pipe, not two cells.
PIPE_RE = re.compile(r"(?<!\\)\|")
# The |---|---| separator under a header.
SEP_RE = re.compile(r"^\|[\s:|-]+\|$")


def cols(line: str) -> int:
    return len(PIPE_RE.findall(line)) - 1


def _safe(s: str) -> str:
    enc = sys.stdout.encoding or "utf-8"
    return s.encode(enc, errors="replace").decode(enc, errors="replace")


def check(path: Path) -> list[str]:
    errors: list[str] = []
    in_table = False
    header_cols = 0
    header_line = 0

    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        s = raw.strip()
        is_row = s.startswith("|") and s.endswith("|") and len(s) > 1

        if is_row and not in_table:
            in_table, header_cols, header_line = True, cols(s), lineno
        elif is_row and in_table:
            if SEP_RE.match(s):
                continue
            n = cols(s)
            if n != header_cols:
                hint = ""
                if n > header_cols and "`" in s:
                    hint = "  (a literal '|' inside a code span? escape it as \\|)"
                errors.append(
                    f"{path.name}:{lineno}  {n} cells vs header's {header_cols} "
                    f"(table starts line {header_line}){hint}\n      {_safe(s)[:96]}"
                )
        elif not is_row:
            in_table = False

    return errors


def main() -> int:
    targets = sorted(REPO.glob("phase-*.md"))
    for extra in ("README.md", "glossary-template.md"):
        p = REPO / extra
        if p.exists():
            targets.append(p)

    errors: list[str] = []
    for path in targets:
        errors.extend(check(path))

    if errors:
        print(f"\nFAIL — {len(errors)} malformed table row(s):\n")
        for e in errors:
            print(f"  {e}")
        print(
            "\nMarkdown drops the overflow silently, so the content is missing from the "
            "portal rather than merely ugly.\n"
        )
        return 1

    print(f"OK — every table row in {len(targets)} file(s) matches its header.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
