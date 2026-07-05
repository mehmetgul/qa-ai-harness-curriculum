"""CLI — `harness run` (drive the grid) and `harness report` (results.jsonl -> markdown)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .arms import ARMS
from .driver import MockDriver
from .orchestration import BudgetTracker, run_grid
from .report import build_report, load_results, to_markdown
from .tasks import load_tasks


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows cp1252 vs emoji/box chars
    except Exception:
        pass

    p = argparse.ArgumentParser(prog="harness", description="The full 6-layer test harness.")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="run the task×arm×seed grid (mock driver)")
    r.add_argument("--tasks", default="data/tasks.json")
    r.add_argument("--results", default="results.jsonl")
    r.add_argument("--seeds", type=int, default=3)
    r.add_argument("--budget", type=float, default=5.0)

    rep = sub.add_parser("report", help="render a markdown report from results.jsonl")
    rep.add_argument("--results", default="results.jsonl")
    rep.add_argument("--out", default=None)

    args = p.parse_args(argv)

    if args.cmd == "run":
        tasks = load_tasks(args.tasks)
        arms = list(ARMS.values())
        seeds = list(range(args.seeds))
        budget = BudgetTracker(args.budget)
        rows = run_grid(tasks, arms, seeds, MockDriver(), budget, Path(args.results))
        print(f"ran {len(rows)} runs across {len(arms)} arms -> {args.results} "
              f"(spent ${budget.spent:.5f})")
        return 0

    if args.cmd == "report":
        report = build_report(load_results(args.results))
        md = to_markdown(report)
        if args.out:
            Path(args.out).write_text(md, encoding="utf-8")
            print(f"wrote {args.out}")
        else:
            print(md)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
