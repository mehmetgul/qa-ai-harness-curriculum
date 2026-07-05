"""`python -m agent_capture capture "task"` and `... replay trace.json`.

  capture  — drive the MockDriver on a task, print a trace summary, save the Trace JSON
  replay   — load a saved Trace and score it (no agent re-run) — proves Trace is the contract
"""
from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from .driver import MockDriver
from .replay import efficiency_score
from .trace import Trace


def _summary(trace: Trace) -> str:
    return (
        f"trace {trace.trace_id}  task={trace.task!r}\n"
        f"  spans={len(trace.spans)}  turns={trace.turn_count()}  "
        f"tokens={trace.total_tokens()}  ms={trace.total_ms():.0f}\n"
        f"  tools={[s.name for s in trace.tool_calls()]}\n"
        f"  final_output={trace.final_output!r}  success={trace.success}"
    )


def cmd_capture(args) -> None:
    trace = MockDriver().run(args.task)
    print(_summary(trace))
    trace.save(args.out)
    print(f"\nWrote {args.out}")


def cmd_replay(args) -> None:
    trace = Trace.load(args.trace)
    print(_summary(trace))
    print(f"\nefficiency_score = {efficiency_score(trace)}  (scored from the saved trace, no agent run)")


def main(argv: Optional[List[str]] = None) -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="Drive an agent and capture a Trace.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("capture")
    c.add_argument("task", nargs="?", default="What is 6 times 7?")
    c.add_argument("--out", default="trace.json")
    c.set_defaults(func=cmd_capture)

    r = sub.add_parser("replay")
    r.add_argument("trace", nargs="?", default="data/example-trace.json")
    r.set_defaults(func=cmd_replay)

    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
