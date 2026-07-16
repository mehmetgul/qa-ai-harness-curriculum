#!/usr/bin/env python3
"""Fail the build on a deprecated model id; report the ones still pending verification.

WHY
---
Model ids rot. This curriculum hardcoded Oct-2024 ids in ~112 places across 8 phases
until the model era ran BACKWARDS as a learner progressed — Phase 0 and 1 current,
Phase 2 stuck in 2024. Worse, the Phase 5 pricing table only knew the old ids, so a
learner who plugged in a current model got a silent $0.00 in the cost column: the
headline metric of the whole capstone, quietly zeroed.

A curriculum whose first principle is "honest measurement" cannot ship that. But the
durable fix is not a fresher snapshot — it is a build that refuses to go green while a
known-dead id is still in the text.

TWO SEVERITIES, on purpose:
  * deprecated          -> FAIL. A confirmed-dead id; we know the replacement.
  * pending_verification -> WARN. Believed stale, replacement NOT yet confirmed against
                            live docs. Loudly tracked, never silently guessed.

That second bucket is the honest part. Inventing a plausible-looking model id would be
exactly the failure this bootcamp teaches against, so an unverified id stays visible as
a warning with a name on it rather than becoming a confident wrong answer.

Usage:  python scripts/check_models.py [--strict]
        --strict also fails on pending_verification (use once they're resolved)
Exit:   0 = clean, 1 = a deprecated id is still present
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
REGISTRY = REPO / "models.json"

SKIP_DIRS = {"node_modules", ".git", "dist", ".venv", "__pycache__", "public", "tasks"}
SKIP_FILES = {"models.json", "check_models.py", "fix_model_ids.py"}


def _safe(s: str) -> str:
    enc = sys.stdout.encoding or "utf-8"
    return s.encode(enc, errors="replace").decode(enc, errors="replace")


def load_registry() -> tuple[dict[str, str], dict[str, str]]:
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    deprecated = {k: v for k, v in reg.get("deprecated", {}).items() if not k.startswith("$")}
    pending = {k: v for k, v in reg.get("pending_verification", {}).items() if not k.startswith("$")}
    return deprecated, pending


def scan(ids: dict[str, str]) -> dict[str, list[str]]:
    """id -> ["path:line", ...]"""
    hits: dict[str, list[str]] = {i: [] for i in ids}
    if not ids:
        return hits

    # Longest first so `claude-3-5-haiku-20241022` isn't reported as `claude-3-5-haiku`.
    ordered = sorted(ids, key=len, reverse=True)
    pattern = re.compile("|".join(re.escape(i) for i in ordered))

    for ext in ("*.md", "*.py", "*.json", "*.yaml", "*.yml", "*.toml"):
        for path in REPO.rglob(ext):
            if any(part in SKIP_DIRS for part in path.parts) or path.name in SKIP_FILES:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for lineno, line in enumerate(text.splitlines(), start=1):
                m = pattern.search(line)
                if m:
                    rel = path.relative_to(REPO).as_posix()
                    hits[m.group(0)].append(f"{rel}:{lineno}")
    return hits


def main() -> int:
    strict = "--strict" in sys.argv
    deprecated, pending = load_registry()

    dep_hits = {k: v for k, v in scan(deprecated).items() if v}
    pen_hits = {k: v for k, v in scan(pending).items() if v}

    if dep_hits:
        n = sum(len(v) for v in dep_hits.values())
        print(f"\nFAIL — {n} deprecated model id(s) still in the curriculum:\n")
        for mid, locs in sorted(dep_hits.items()):
            print(f"  {mid}  ({len(locs)}x) — {_safe(deprecated[mid])}")
            for loc in locs[:4]:
                print(f"      {loc}")
            if len(locs) > 4:
                print(f"      ... and {len(locs) - 4} more")
        print("\nRun: python scripts/fix_model_ids.py --apply\n")

    if pen_hits:
        n = sum(len(v) for v in pen_hits.values())
        label = "FAIL" if strict else "WARN"
        print(f"\n{label} — {n} id(s) pending verification against live provider docs:\n")
        for mid, locs in sorted(pen_hits.items()):
            print(f"  {mid}  ({len(locs)}x) — {_safe(pending[mid])}")
        print(
            "\nThese are believed stale but NOT auto-replaced: the current replacement "
            "was never confirmed, and guessing a model id is the exact failure this "
            "curriculum teaches against. Confirm against the provider's live docs, add "
            "the replacement to fix_model_ids.py, then move the entry to `deprecated`.\n"
        )

    if dep_hits or (strict and pen_hits):
        return 1

    if not pen_hits:
        print("OK — no deprecated or pending model ids.")
    else:
        print(f"OK — no deprecated ids. ({sum(len(v) for v in pen_hits.values())} pending, see above.)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
