#!/usr/bin/env python3
"""Migrate deprecated model IDs to the ones registered in models.json.

WHY
---
The curriculum hardcoded Oct-2024 model IDs in ~112 places across 8 phases and the
starter/reference packages. The result was absurd on its own terms: the model era ran
BACKWARDS as a learner progressed (Phase 0 and 1 current, Phase 2 stuck in 2024), and a
"current" pricing table silently costed real runs at $0.00.

SCOPE — deliberately partial, and that is the honest part
--------------------------------------------------------
This migrates the ANTHROPIC ids only. The ~87 `gpt-4o-mini` occurrences are NOT touched,
because the current OpenAI id could not be verified from live docs at the time of
writing, and inventing a plausible-looking model id is precisely the failure this
curriculum exists to teach against. They are tracked in models.json under
`pending_verification` and reported by scripts/check_models.py, which is a far better
state than a confident wrong answer.

Usage:  python scripts/fix_model_ids.py [--apply]
        (default is a dry run)
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# old -> new. Anthropic only; see the scope note above.
# Longest-first ordering matters: claude-3-5-haiku-latest must be replaced before any
# shorter prefix could match it.
MIGRATIONS: list[tuple[str, str]] = [
    ("claude-3-5-sonnet-20241022", "claude-sonnet-5"),
    ("claude-3-5-haiku-20241022", "claude-haiku-4-5"),
    ("claude-3-5-haiku-latest", "claude-haiku-4-5"),
    ("claude-3-5-sonnet-latest", "claude-sonnet-5"),
    # Not a real id at all — a malformed one that appeared in a CLI example.
    ("claude-3-haiku", "claude-haiku-4-5"),
]

SKIP_DIRS = {"node_modules", ".git", "dist", ".venv", "__pycache__", "public"}

# Files that legitimately name the old ids: the registry defines them as deprecated,
# the planning docs quote the defect, and this script maps them.
SKIP_FILES = {"models.json", "fix_model_ids.py", "check_models.py"}


def targets() -> list[Path]:
    out: list[Path] = []
    for ext in ("*.md", "*.py", "*.json", "*.yaml", "*.yml", "*.toml"):
        for p in REPO.rglob(ext):
            if any(part in SKIP_DIRS for part in p.parts):
                continue
            if p.name in SKIP_FILES or "tasks" in p.parts:
                continue
            out.append(p)
    return sorted(out)


def main() -> int:
    apply = "--apply" in sys.argv
    total = 0
    touched = 0

    for path in targets():
        try:
            original = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        updated = original
        notes: list[str] = []
        for old, new in MIGRATIONS:
            n = updated.count(old)
            if n:
                updated = updated.replace(old, new)
                notes.append(f"{n}x {old} -> {new}")

        if not notes:
            continue

        touched += 1
        total += sum(int(n.split("x")[0]) for n in notes)
        print(f"\n{path.relative_to(REPO).as_posix()}")
        for note in notes:
            print(f"  - {note}")

        if apply and updated != original:
            # newline="" is load-bearing on Windows: Path.write_text would translate
            # "\n" to CRLF and silently break the portal's markdown parser, which
            # matches line-anchored headings. This bit us once already.
            with path.open("w", encoding="utf-8", newline="") as fh:
                fh.write(updated)

    print(f"\n{'APPLIED' if apply else 'DRY RUN'} — {total} id(s) in {touched} file(s).")
    if not apply:
        print("Re-run with --apply. Verify with: git diff --stat")
    return 0


if __name__ == "__main__":
    sys.exit(main())
