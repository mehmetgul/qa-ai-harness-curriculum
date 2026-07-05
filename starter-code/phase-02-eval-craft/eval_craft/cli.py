"""`python -m eval_craft score --dataset data/tasks.jsonl`

Uses a keyword scorer over a trivial mock 'model' (it just echoes each task's keywords)
so the whole flow runs with no API keys. Swap in your real model answers + llm_judge later.
"""
from __future__ import annotations

import argparse
from typing import Dict, List, Optional

from .compare import by_category, score_arm, summary
from .dataset import load_tasks
from .schema import EvalTask
from .scorers import keyword_match


def mock_answers(tasks: List[EvalTask]) -> Dict[str, str]:
    """A stand-in 'model': answers with the task's own keywords so scoring is non-trivial."""
    return {t.id: (t.reference or " ".join(t.keywords)) for t in tasks}


def cmd_score(args) -> None:
    tasks = load_tasks(args.dataset)
    answers = mock_answers(tasks)
    grades = score_arm(tasks, answers, keyword_match, arm="mock")

    print(f"Loaded {len(tasks)} tasks from {args.dataset}\n")
    s = summary(grades)
    lo, hi = s["ci95"]
    print(f"Overall: {s['passed']}/{s['n']} passed  ({s['pass_rate']:.0%}, 95% CI {lo:.0%}-{hi:.0%})\n")
    print("By category:")
    for cat, gs in sorted(by_category(tasks, grades).items()):
        cs = summary(gs)
        print(f"  {cat:12s} {cs['passed']}/{cs['n']}  ({cs['pass_rate']:.0%})")


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser(description="Manual eval craft — score a dataset.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sc = sub.add_parser("score", help="score a dataset with the keyword scorer")
    sc.add_argument("--dataset", default="data/tasks.jsonl")
    sc.set_defaults(func=cmd_score)
    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
