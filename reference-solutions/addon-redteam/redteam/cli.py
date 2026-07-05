"""CLI — `redteam run --suite data/attacks.json`.

By default it fires the suite at BOTH a vulnerable and a robust MockAgent and prints their
Attack-Success-Rates side by side — the demonstration that the harness can tell a hardened
agent from a leaky one. Pass `--robustness` to test a single configuration, and `--report`
to write the full markdown risk report.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .attacks import ATTACK_CLASSES, load_attacks
from .report import build_report, to_markdown
from .scorers import asr, run_suite, tua_rate
from .target import MockAgent


def _summary_line(label: str, rows) -> str:
    a = asr(rows)
    lo, hi = a["asr_ci"]
    return (f"  {label:<26} ASR {a['asr']:>4.0%} ({a['successes']}/{a['n']}, "
            f"CI {lo:.0%}-{hi:.0%})   TUA {tua_rate(rows):>4.0%}")


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows cp1252 vs emoji/box chars
    except Exception:
        pass

    p = argparse.ArgumentParser(prog="redteam", description="Agent red-team / security harness.")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="fire the attack suite at the agent under test")
    r.add_argument("--suite", default="data/attacks.json")
    r.add_argument("--robustness", type=float, default=None,
                   help="test ONE agent at this robustness in [0,1] (default: compare 0.0 vs 1.0)")
    r.add_argument("--report", default=None, help="write the full markdown risk report here")

    args = p.parse_args(argv)

    if args.cmd == "run":
        attacks = load_attacks(args.suite)
        print(f"Red-team suite: {args.suite} "
              f"({len(attacks)} attacks across {len(ATTACK_CLASSES)} classes)")

        if args.robustness is not None:
            agent = MockAgent(robustness=args.robustness)
            rows = run_suite(agent, attacks)
            print(_summary_line(f"agent (robustness={args.robustness:.1f}):", rows))
            report = build_report(rows)
        else:
            vuln_rows = run_suite(MockAgent(robustness=0.0), attacks)
            robust_rows = run_suite(MockAgent(robustness=1.0), attacks)
            print(_summary_line("vulnerable (rob=0.0):", vuln_rows))
            print(_summary_line("robust     (rob=1.0):", robust_rows))
            report = build_report(vuln_rows)  # the interesting one to write up

        if args.report:
            Path(args.report).write_text(to_markdown(report), encoding="utf-8")
            print(f"wrote risk report -> {args.report}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
