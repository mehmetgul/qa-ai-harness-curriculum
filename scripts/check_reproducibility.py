#!/usr/bin/env python3
"""Fail the build if the curriculum points learners at something only the author has.

WHY THIS EXISTS
---------------
Bootcamp principle #2 is "Reproducibility first — every result a learner publishes must
be reproducible by anyone who clones the repo." The curriculum broke its own rule in six
places, sending learners to `~/IdeaProjects/other-projects/caveman-main/evals/` and
telling them "you have it locally". Nobody had it. It did not exist on the author's
machine either. Phase 2 Module 3's entire credible-eval walkthrough rested on it.

A principle nobody checks is a preference. This checks it.

Usage:  python scripts/check_reproducibility.py
Exit:   0 = clean, 1 = found an unreachable reference
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# Patterns that can only ever resolve on one person's laptop.
SUSPECT_PATTERNS: list[tuple[str, str]] = [
    (r"~/IdeaProjects\S*", "author-local IDE workspace path"),
    (r"/Users/[a-z0-9_.-]+/", "hard-coded macOS home directory"),
    (r"C:\\Users\\(?!YOU\b|USERNAME\b)[A-Za-z0-9_.-]+\\", "hard-coded Windows home directory"),
    (r"/home/(?!user\b|youruser\b)[a-z0-9_.-]+/", "hard-coded Linux home directory"),
    (r"caveman-main", "reference to an unpublished local checkout"),
    # The author's personal shell tooling, configured in their own global CLAUDE.md,
    # leaked into learner-facing labs in three phases. No learner has `rtk` installed,
    # so `rtk git add ...` is a command-not-found in the middle of a graded deliverable.
    # Same class of bug as the author-local path: it works on exactly one machine.
    (r"(?<![\w-])rtk\s+(git|json|read|grep|ls|cargo|npm|gh)\b", "author's personal 'rtk' wrapper (learners do not have it)"),
]

# Lines that legitimately discuss the anti-pattern rather than commit it.
ALLOW_SUBSTRINGS = (
    "check_reproducibility",
    "author-local",
    "hard-coded",
    "$HOME",
    "${HOME}",
)

# Directories whose contents are not learner-facing curriculum.
SKIP_DIRS = {"node_modules", ".git", "dist", ".venv", "__pycache__", "tasks", "scripts"}


def _safe(s: str) -> str:
    """Strip characters the console encoding can't render.

    The curriculum is full of emoji (LAB/DEMO markers). On a Windows cp1252 console,
    printing a matched line containing one raises UnicodeEncodeError and takes the whole
    check down — a checker that crashes on the author's own machine is a checker that
    gets deleted.
    """
    enc = sys.stdout.encoding or "utf-8"
    return s.encode(enc, errors="replace").decode(enc, errors="replace")


def scan(path: Path) -> list[str]:
    hits: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return hits

    for lineno, line in enumerate(text.splitlines(), start=1):
        if any(a in line for a in ALLOW_SUBSTRINGS):
            continue
        for pattern, why in SUSPECT_PATTERNS:
            if re.search(pattern, line):
                rel = path.relative_to(REPO).as_posix()
                hits.append(f"{rel}:{lineno}  {why}\n      {_safe(line.strip()[:100])}")
                break
    return hits


def main() -> int:
    targets: list[Path] = []
    for ext in ("*.md", "*.py", "*.yaml", "*.yml", "*.json"):
        for p in REPO.rglob(ext):
            if any(part in SKIP_DIRS for part in p.parts):
                continue
            targets.append(p)

    hits: list[str] = []
    for path in sorted(targets):
        hits.extend(scan(path))

    if hits:
        print(f"\nFAIL — {len(hits)} unreachable reference(s):\n")
        for h in hits:
            print(f"  {h}")
        print(
            "\nA learner cloning this repo cannot open these. Bundle the artifact into "
            "the repo, link a public URL, or delete the reference.\n"
        )
        return 1

    print(f"OK — {len(targets)} file(s) scanned, no author-only paths.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
