#!/usr/bin/env python3
"""Stdlib-only smoke check — proves every portfolio artifact exists with its required
sections. The starter passes as-is; the reference version additionally asserts no
placeholders remain and the portfolio leads with a headline number.
"""
from __future__ import annotations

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
    ok = all(results)
    print("\nVALIDATE:", "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
