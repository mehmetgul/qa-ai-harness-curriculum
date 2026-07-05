"""Run a suite over a model and score every case — capture-don't-crash."""
from __future__ import annotations

from typing import Callable

from .report import CaseResult, Report
from .task import EvalCase, Suite

AnswerFn = Callable[[EvalCase], str]
Scorer = Callable[[EvalCase, str], float]  # returns a 0..1 score


def run_suite(suite: Suite, answer_fn: AnswerFn, scorer: Scorer, pass_at: float = 0.5) -> Report:
    results = []
    for case in suite.cases:
        try:
            score = scorer(case, answer_fn(case))
        except Exception:
            score = 0.0
        results.append(CaseResult(id=case.id, passed=score >= pass_at, score=score))
    passed = sum(1 for r in results if r.passed)
    n = len(results)
    return Report(
        suite=suite.name,
        threshold=suite.threshold,
        n=n,
        passed=passed,
        pass_rate=passed / n if n else 0.0,
        results=results,
    )
