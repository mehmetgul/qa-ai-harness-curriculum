"""CLI — `eval-prod drift` and `eval-prod canary`, reading JSON input. utf-8 stdout."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .canary import evaluate_canary
from .drift import detect_drift
from .report import canary_report, drift_section


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows cp1252 vs box/emoji chars
    except Exception:
        pass

    p = argparse.ArgumentParser(prog="eval-prod", description="Keep evals running in production.")
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("drift", help="PSI + mean-shift drift between two score sets")
    d.add_argument("--baseline", default="data/baseline_scores.json")
    d.add_argument("--current", default="data/current_scores.json")

    c = sub.add_parser("canary", help="promote|hold gate from a canary-vs-stable JSON")
    c.add_argument("--input", default="data/canary.json")
    c.add_argument("--fail-on-hold", action="store_true",
                   help="exit non-zero when the decision is 'hold' (for CI gating)")

    args = p.parse_args(argv)

    if args.cmd == "drift":
        base = _load(args.baseline)["scores"]
        cur = _load(args.current)["scores"]
        res = detect_drift(base, cur)
        print(drift_section(res))
        print(json.dumps(res.to_dict()))
        return 0

    if args.cmd == "canary":
        dec = evaluate_canary(_load(args.input))
        print(canary_report(dec))
        if args.fail_on_hold and dec.decision == "hold":
            return 1
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
