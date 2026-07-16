#!/usr/bin/env python3
"""One-shot migration: repair the phase-renumber off-by-one in lab deliverable paths.

THE BUG
-------
Phase 1 (Agentic Toolchain) was inserted into the curriculum after the original
sequence was written (the README still marks it "NEW"). Every phase from the old
Phase 1 onward shifted up by one — but the lab paths inside the prose never did.
Result: Phase 2 tells learners to commit work to `phase-1/`, Phase 3 to `phase-2/`,
and so on, all the way to Phase 7 → `phase-6/`.

The scheme is internally *consistent* (Phase 3 correctly points at `phase-1/` when it
means "the previous phase's repo") — it is globally shifted by exactly one. Phase 0 is
untouched because it precedes the insertion point.

WHY A SCRIPT
------------
~134 occurrences across 6 files, and the order of replacement is load-bearing:
phase-03 contains BOTH `phase-2/` (its own work) and `phase-1/` (the prior phase's).
Replacing ascending would turn `phase-1/`→`phase-2/` and then sweep those freshly
written `phase-2/` up to `phase-3/` — silently corrupting the cross-references.
Descending order is therefore mandatory. That subtlety is exactly why this is a
reviewable script and not a pile of hand edits.

ALSO NORMALIZED
---------------
The newer bolted-on modules (Phase 3 M10, Phase 4 M11) use `phase3/`, `phase4/` — the
CORRECT number, but without the dash. Those get normalized to `phase-N/`, not shifted.

Usage:  python scripts/fix_lab_paths.py [--apply]
        (default is a dry run; --apply writes)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# file -> (its own current WRONG dir number, the correct number)
# Phase 0 is correct already; Phase 1 and 8 have no deliverable dirs.
SHIFTS = {
    "phase-02-manual-eval-craft.md": 2,
    "phase-03-eval-automation.md": 3,
    "phase-04-driver-capture.md": 4,
    "phase-05-full-harness.md": 5,
    "phase-06-production-infra.md": 6,
    "phase-07-build-to-test.md": 7,
}

# The newer modules already use the right number, just no dash.
NO_DASH = {
    "phase-03-eval-automation.md": [("phase3/", "phase-3/")],
    "phase-04-driver-capture.md": [("phase4/", "phase-4/")],
}


def migrate(text: str, filename: str) -> tuple[str, list[str]]:
    notes: list[str] = []

    # 1) Shift every phase-N/ up by one, for N >= 1, DESCENDING.
    #    Descending prevents the double-shift: phase-03 holds BOTH phase-2/ (its own)
    #    and phase-1/ (the prior phase's). Ascending would push phase-1/ to phase-2/
    #    and then sweep it again to phase-3/.
    #    phase-0/ is deliberately excluded: Phase 0 predates the insertion point.
    #    The no-dash variants (phase3/) are invisible to this pass — which is the point.
    for n in range(7, 0, -1):
        wrong = f"phase-{n}/"
        right = f"phase-{n + 1}/"
        count = text.count(wrong)
        if count:
            text = text.replace(wrong, right)
            notes.append(f"shifted {count}x {wrong} -> {right}")

    # 2) Normalize the no-dash variants LAST. These come from the newer bolted-on
    #    modules and ALREADY carry the correct phase number — they must never be
    #    shifted, only re-spelled. Running this before step 1 would let the shift
    #    catch them and push them one phase too far (the dry run caught exactly that).
    for wrong, right in NO_DASH.get(filename, []):
        n = len(re.findall(rf"(?<!-){re.escape(wrong)}", text))
        if n:
            text = re.sub(rf"(?<!-){re.escape(wrong)}", right, text)
            notes.append(f"normalized {n}x {wrong} -> {right} (already-correct number)")

    return text, notes


def main() -> int:
    apply = "--apply" in sys.argv
    total = 0

    for filename in SHIFTS:
        path = REPO / filename
        if not path.exists():
            print(f"  SKIP (missing): {filename}")
            continue

        original = path.read_text(encoding="utf-8")
        updated, notes = migrate(original, filename)

        if not notes:
            continue

        print(f"\n{filename}")
        for note in notes:
            print(f"  - {note}")
        total += sum(int(n.split("x")[0].split()[-1]) for n in notes)

        if apply and updated != original:
            # newline="" is load-bearing on Windows. Path.write_text defaults to
            # translating "\n" -> os.linesep, which silently rewrote all six phase
            # files from LF to CRLF on the first run. The portal's markdown parser
            # then matched zero headings and emitted six EMPTY phases -- while still
            # exiting 0. Never let a text migration decide your line endings for you.
            with path.open("w", encoding="utf-8", newline="") as fh:
                fh.write(updated)

    print(f"\n{'APPLIED' if apply else 'DRY RUN'} — {total} path(s) affected.")
    if not apply:
        print("Re-run with --apply to write. Verify with: git diff --stat")
    return 0


if __name__ == "__main__":
    sys.exit(main())
