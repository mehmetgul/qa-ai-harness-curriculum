#!/usr/bin/env python3
"""Compile-check every Python block in the curriculum markdown.

Why: `phase-07` shipped a `debate()` whose signature put a non-default argument after
a default one — a hard SyntaxError, in a DEMO block learners are told to copy and run.
It survived because nothing ever asked Python to parse the teaching material. This does.

Scope: syntax only (`ast.parse`). It cannot know whether `call_llm` is defined — that's
check_undefined_names.py's job. Snippets are not executed; nothing here costs an API call.

Blocks that are deliberately incomplete are skipped. Mark them explicitly:
    ```python
    # doctest: +SKIP        <- or any marker in SKIP_MARKERS
    ...
    ```

Usage:  python scripts/check_code_blocks.py [--verbose]
Exit:   0 = all blocks parse, 1 = at least one syntax error
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# A fenced block whose info-string starts with `python` (```python, ```python title=…).
BLOCK_RE = re.compile(r"^```python[^\n]*\n(.*?)^```", re.MULTILINE | re.DOTALL)

# Markers meaning "this fragment is illustrative, not runnable".
# Matched case-insensitively anywhere in the block, so an author can write the word
# naturally in a comment ("# pseudocode — you write the loop") instead of bolting on
# ceremony. The point is to make "is this runnable?" an explicit authoring decision.
SKIP_MARKERS = (
    "doctest: +skip",
    "pseudocode",
    "sketch",
    "illustrative",
)


def _looks_like_a_fragment(src: str) -> bool:
    """True for snippets that were never meant to stand alone.

    A bare `...` body, a leading `else:`/`except:`, or a top-level `await` are all
    normal in teaching prose but are not valid standalone modules. Skipping these is
    what keeps the check honest: a checker that cries wolf gets disabled, and a
    disabled check is worse than no check.
    """
    stripped = src.strip()
    if not stripped:
        return True
    lowered = src.lower()
    if any(m in lowered for m in SKIP_MARKERS):
        return True
    # Continuation fragments: block starts mid-statement.
    first = stripped.splitlines()[0].lstrip()
    if first.startswith(("else:", "elif ", "except", "finally:", ")", "]", "}", ".")):
        return True
    # Top-level await is valid in a notebook/REPL context but not in a module.
    if re.search(r"^\s*await\s", src, re.MULTILINE) and "async def" not in src:
        return True
    return False


def check_file(path: Path, verbose: bool = False) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    checked = 0

    for match in BLOCK_RE.finditer(text):
        src = match.group(1)
        # 1-indexed line of the block's first code line.
        start_line = text[: match.start()].count("\n") + 2

        if _looks_like_a_fragment(src):
            continue

        checked += 1
        try:
            ast.parse(src)
        except SyntaxError as exc:
            # exc.lineno is relative to the block; map it back to the file.
            file_line = start_line + (exc.lineno or 1) - 1
            rel = path.relative_to(REPO).as_posix()
            errors.append(f"{rel}:{file_line}  SyntaxError: {exc.msg}")

    if verbose:
        rel = path.relative_to(REPO).as_posix()
        print(f"  {rel}: {checked} block(s) parsed")

    return errors


def main() -> int:
    verbose = "--verbose" in sys.argv

    targets = sorted(REPO.glob("phase-*.md"))
    for extra in ("glossary-template.md", "README.md"):
        p = REPO / extra
        if p.exists():
            targets.append(p)

    if not targets:
        print("check_code_blocks: no phase markdown found — wrong cwd?", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    for path in targets:
        all_errors.extend(check_file(path, verbose=verbose))

    if all_errors:
        print(f"\nFAIL — {len(all_errors)} Python block(s) do not parse:\n")
        for err in all_errors:
            print(f"  {err}")
        print(
            "\nThese are blocks learners are told to copy and run. Fix the block, or if "
            "it is deliberately a fragment, add a '# doctest: +SKIP' marker.\n"
        )
        return 1

    print(f"OK — every Python block in {len(targets)} file(s) parses.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
