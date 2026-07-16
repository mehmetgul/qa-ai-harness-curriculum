#!/usr/bin/env python3
"""Fail the build if a phase tells learners to commit work to another phase's directory.

WHY THIS EXISTS
---------------
Phase 1 (Agentic Toolchain) was inserted after the original sequence was written. Every
downstream phase kept writing its deliverables one directory back: Phase 2 -> `phase-1/`,
Phase 3 -> `phase-2/`, ... Phase 7 -> `phase-6/`. 140 paths across 6 files. It was
internally consistent, which is exactly why it survived review — three separate reviewers
each spotted their own slice and none saw the pattern.

The rule enforced here: **a phase writes to its own directory.**

Backward references are legitimate and allowed — Phase 3 saying "your `phase-2/` repo
from last phase" is correct. Forward references are not: nothing should tell a learner to
write into a phase they haven't reached.

Usage:  python scripts/check_lab_paths.py
Exit:   0 = clean, 1 = a phase writes somewhere it shouldn't
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

PHASE_FILE_RE = re.compile(r"^phase-(\d\d)-")

# Directory paths: phase-3/foo, phase3/foo
PATH_RE = re.compile(r"phase-?(\d+)/")

# Quoted path SEGMENTS: Path(...) / "phase-2" / "dataset", os.path.join(.., "phase-2", ..)
# These carry no slash, so PATH_RE never saw them — which is exactly how three of them
# survived the original migration untouched.
QUOTED_RE = re.compile(r"""["']phase-(\d+)["']""")

# Python module paths: `python -m phase-3.sql_eval.gate`, `from phase-3.sql_eval import x`
# These are ALWAYS wrong, whatever the number: Python module names cannot contain a
# hyphen, so `phase-3` is not importable and the command cannot run. The package is
# `sql_eval`; the phase directory is just where you run from.
MODULE_RE = re.compile(r"(?:python\s+-m\s+|from\s+|import\s+)phase-?\d+\.")

# Verbs that mean "put your work here" — these must target the phase's own directory.
# A bare mention ("your phase-2/ repo from last phase") is a reference, not a write.
WRITE_CUES = (
    "commit",
    "save to",
    "save it",
    "write to",
    "create",
    "deliverable",
    "add to",
)


def main() -> int:
    errors: list[str] = []
    checked = 0

    for path in sorted(REPO.glob("phase-*.md")):
        m = PHASE_FILE_RE.match(path.name)
        if not m:
            continue
        own = int(m.group(1))
        text = path.read_text(encoding="utf-8")

        for lineno, line in enumerate(text.splitlines(), start=1):
            # A hyphenated phase dir can never be a Python module — flag regardless
            # of which number it names.
            if MODULE_RE.search(line):
                errors.append(
                    f"{path.name}:{lineno}  `phase-N.<pkg>` is not importable — Python "
                    f"module names cannot contain a hyphen. Run from inside the phase "
                    f"directory instead.\n      {line.strip()[:90]}"
                )

            found = PATH_RE.findall(line) + QUOTED_RE.findall(line)
            if not found:
                continue
            checked += 1
            lowered = line.lower()
            is_write = any(cue in lowered for cue in WRITE_CUES)

            for num_s in found:
                num = int(num_s)
                if num == own:
                    continue
                rel = f"{path.name}:{lineno}"
                if num > own:
                    errors.append(
                        f"{rel}  FORWARD ref to phase-{num}/ from Phase {own} "
                        f"— learners haven't reached it yet\n      {line.strip()[:90]}"
                    )
                elif is_write:
                    errors.append(
                        f"{rel}  Phase {own} says to WRITE into phase-{num}/ "
                        f"— a phase writes to its own directory\n      {line.strip()[:90]}"
                    )
                # else: a backward *reference* — legitimate, stay quiet.

    if errors:
        print(f"\nFAIL — {len(errors)} misdirected lab path(s):\n")
        for e in errors:
            print(f"  {e}")
        print(
            "\nThis is the phase-renumber off-by-one guard. If you inserted or moved a "
            "phase, run scripts/fix_lab_paths.py rather than editing by hand.\n"
        )
        return 1

    print(f"OK — {checked} path reference(s) across the phases, each pointing where it should.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
