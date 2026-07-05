"""`eval-ci` — the two CI verbs.

  gate      — evaluate the incoming run against the rolling baseline; print ✅/❌ and exit 1
              on a regression so the PR is BLOCKED.
  dashboard — render the markdown status page (recent runs, baseline, gate + drift verdict).

stdout is forced to utf-8 so the ✅/❌/⚠️ don't crash a Windows cp1252 console.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from .baseline import update_baseline
from .dashboard import render_dashboard
from .drift import check_drift
from .gate import check_gate
from .store import RunRecord, load_history, load_run


def cmd_gate(args) -> int:
    history = load_history(args.history)
    incoming = load_run(args.run)
    baseline = update_baseline(history, window=args.window)
    decision = check_gate(incoming, baseline, tolerance=args.tolerance)
    drift = check_drift(incoming, baseline)

    print(f"{'✅ gate PASS' if decision.passed else '❌ gate FAIL'} — {decision.reason}")
    if drift.alert:
        print(f"⚠️  drift {drift.severity.upper()} — {drift.reason}")
    return 0 if decision.passed else 1


def cmd_dashboard(args) -> int:
    history = load_history(args.history)
    incoming: Optional[RunRecord] = None

    if args.run:
        incoming = load_run(args.run)
        table_hist = history
        baseline = update_baseline(history, window=args.window)
    elif history:
        # no explicit run: treat the newest history entry as the run under test,
        # with the baseline computed over everything before it.
        incoming = history[-1]
        table_hist = history[:-1]
        baseline = update_baseline(history[:-1], window=args.window)
    else:
        table_hist = history
        baseline = update_baseline(history, window=args.window)

    gate = drift = None
    if incoming is not None:
        gate = check_gate(incoming, baseline, tolerance=args.tolerance)
        drift = check_drift(incoming, baseline)

    md = render_dashboard(table_hist, baseline, incoming, gate, drift)
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        print(md)
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    try:  # keep ✅/❌/⚠️ readable on Windows' cp1252 console
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser(
        prog="eval-ci",
        description="Production eval-in-CI service: rolling baseline, regression gate, "
                    "drift monitor, dashboard.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("gate", help="block a PR when the incoming run regresses vs the baseline")
    g.add_argument("--run", default="data/incoming.json")
    g.add_argument("--history", default="data/history.jsonl")
    g.add_argument("--window", type=int, default=5)
    g.add_argument("--tolerance", type=float, default=0.05)
    g.set_defaults(func=cmd_gate)

    d = sub.add_parser("dashboard", help="render the markdown status dashboard")
    d.add_argument("--history", default="data/history.jsonl")
    d.add_argument("--run", default=None)
    d.add_argument("--window", type=int, default=5)
    d.add_argument("--tolerance", type=float, default=0.05)
    d.add_argument("--out", default=None)
    d.set_defaults(func=cmd_dashboard)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
