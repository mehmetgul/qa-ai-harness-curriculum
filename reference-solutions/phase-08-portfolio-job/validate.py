#!/usr/bin/env python3
"""Stdlib-only smoke check. Structure + (reference-only) no placeholders remain and the
portfolio leads with a concrete headline number. A portfolio with an unfilled [BRACKET] is
worse than none — this fails if one slips through.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

REQUIRED = {
    "portfolio/index.html": ["headline", "Case studies", "Contact"],
    "case-studies/TEMPLATE.md": ["## Problem", "## Approach", "## Result", "## Trade-offs"],
    "case-studies/case-study-1-harness.md": ["## Headline", "## Result", "## Trade-offs"],
    "case-studies/case-study-2-addon.md": ["## Headline", "## Result"],
    "case-studies/case-study-3-prod.md": ["## Headline", "## Result"],
    "resume/resume.md": ["## Positioning", "## Selected work", "## Skills"],
    "interview-prep/system-design-defense.md": ["## Walk-through", "tough questions"],
}

# TEMPLATE.md is intentionally a blank template; everything else must be filled in.
FILLED = [p for p in REQUIRED if p != "case-studies/TEMPLATE.md"]
PLACEHOLDER = re.compile(r"\[[A-Z][^\]]*\]|TODO")


def check(label: str, ok: bool) -> bool:
    print(f"  [{'OK' if ok else 'FAIL'}] {label}")
    return ok


def main() -> int:
    results = []
    for rel, sections in REQUIRED.items():
        path = ROOT / rel
        if not path.exists():
            results.append(check(f"{rel} exists", False))
            continue
        text = path.read_text(encoding="utf-8")
        for s in sections:
            results.append(check(f"{rel}: has '{s}'", s in text))

    # reference-only: filled artifacts carry no leftover placeholders
    for rel in FILLED:
        text = (ROOT / rel).read_text(encoding="utf-8")
        m = PLACEHOLDER.search(text)
        results.append(check(f"{rel}: no placeholders left", m is None))

    # the portfolio leads with a concrete number (a %/$ figure in the headline block)
    html = (ROOT / "portfolio/index.html").read_text(encoding="utf-8")
    head = html.split('class="headline"')[1][:400]
    results.append(check("portfolio headline has a number", bool(re.search(r"\d+%|\$\d", head))))

    ok = all(results)
    print("\nVALIDATE:", "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
