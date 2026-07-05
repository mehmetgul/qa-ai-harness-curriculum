"""`python -m eval_suite run` and `... gate` — the two CI verbs.

  run   — execute the suite, print a report, write results.json
  gate  — compare results.json to a baseline and exit non-zero on regression (blocks the PR)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from .gate import check_gate
from .models import keyword_model, keyword_scorer
from .report import Report
from .runner import run_suite
from .task import Suite


def load_suite(path) -> Suite:
    return Suite(**json.loads(Path(path).read_text(encoding="utf-8")))


def cmd_run(args) -> None:
    suite = load_suite(args.suite)
    report = run_suite(suite, keyword_model, keyword_scorer)
    print(report.to_markdown())
    report.save(args.out)
    print(f"\nWrote {args.out}")
    sys.exit(0 if report.meets_threshold() else 1)


def cmd_gate(args) -> None:
    current = Report.load(args.current)
    baseline = Report.load(args.baseline) if args.baseline and Path(args.baseline).exists() else None
    result = check_gate(current, baseline, tolerance=args.tolerance)
    if result.ok:
        print("✅ gate passed")
    else:
        print("❌ gate failed:")
        for r in result.reasons:
            print(f"  - {r}")
    sys.exit(0 if result.ok else 1)


def main(argv: Optional[List[str]] = None) -> None:
    try:  # keep the ✅/❌ report readable on Windows' cp1252 console
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="Automated eval suite with a CI regression gate.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run")
    r.add_argument("--suite", default="data/suite.json")
    r.add_argument("--out", default="results.json")
    r.set_defaults(func=cmd_run)

    g = sub.add_parser("gate")
    g.add_argument("--current", default="results.json")
    g.add_argument("--baseline", default="baselines/main.json")
    g.add_argument("--tolerance", type=float, default=0.02)
    g.set_defaults(func=cmd_gate)

    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
