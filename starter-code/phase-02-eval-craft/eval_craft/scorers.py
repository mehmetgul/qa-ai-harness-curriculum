"""Scorers turn (task, answer) into a Grade.

`exact_match` and `keyword_match` are done. `llm_judge` is your lab — an LLM-as-judge
is the heart of Phase 2, and getting it *calibrated* (agreement with humans, position-swap
control) is what separates a real eval from a vibe check.
"""
from __future__ import annotations

from typing import Callable, Optional, Tuple

from .schema import EvalTask, Grade


def exact_match(task: EvalTask, answer: str, arm: str = "model") -> Grade:
    passed = task.reference is not None and answer.strip().lower() == task.reference.strip().lower()
    return Grade(task_id=task.id, arm=arm, passed=passed, score=1.0 if passed else 0.0,
                 rationale="exact match" if passed else "did not match reference")


def keyword_match(task: EvalTask, answer: str, arm: str = "model") -> Grade:
    if not task.keywords:
        return Grade(task_id=task.id, arm=arm, passed=False, rationale="no keywords defined")
    a = answer.lower()
    hits = [k for k in task.keywords if k.lower() in a]
    frac = len(hits) / len(task.keywords)
    return Grade(task_id=task.id, arm=arm, passed=frac >= 0.5, score=frac,
                 rationale=f"{len(hits)}/{len(task.keywords)} keywords present")


# A judge_fn takes (task, answer) and returns (passed, rationale).
JudgeFn = Callable[[EvalTask, str], Tuple[bool, str]]


def llm_judge(task: EvalTask, answer: str, arm: str = "model", judge_fn: Optional[JudgeFn] = None) -> Grade:
    # TODO(LAB): implement an LLM-as-judge.
    #   - Build a grading prompt (task + rubric/reference + the answer).
    #   - If judge_fn is None, lazy-import your LLM client and call it (see reference solution).
    #   - Parse a PASS/FAIL + a one-line rationale into a Grade.
    #   - For pairwise A-vs-B judging, grade BOTH orderings and only count agreement
    #     (the position-swap control that kills position bias).
    raise NotImplementedError("implement llm_judge (Phase 2, Modules 4-6)")
