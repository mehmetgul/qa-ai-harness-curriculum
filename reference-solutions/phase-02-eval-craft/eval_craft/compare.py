"""Score a whole dataset for one arm, and bucket results by category."""
from __future__ import annotations

from collections import defaultdict
from typing import Callable, Dict, List

from .schema import EvalTask, Grade
from .stats import pass_rate, wilson_ci

Scorer = Callable[[EvalTask, str, str], Grade]


def score_arm(tasks: List[EvalTask], answers: Dict[str, str], scorer: Scorer, arm: str) -> List[Grade]:
    """Run `scorer` over every task using that arm's answer (keyed by task id)."""
    grades = []
    for t in tasks:
        grades.append(scorer(t, answers.get(t.id, ""), arm))
    return grades


def by_category(tasks: List[EvalTask], grades: List[Grade]) -> Dict[str, List[Grade]]:
    cat = {t.id: t.category for t in tasks}
    buckets: Dict[str, List[Grade]] = defaultdict(list)
    for g in grades:
        buckets[cat.get(g.task_id, "general")].append(g)
    return dict(buckets)


def summary(grades: List[Grade]) -> dict:
    n = len(grades)
    k = sum(1 for g in grades if g.passed)
    lo, hi = wilson_ci(k, n)
    return {"n": n, "passed": k, "pass_rate": pass_rate(grades), "ci95": (lo, hi)}
