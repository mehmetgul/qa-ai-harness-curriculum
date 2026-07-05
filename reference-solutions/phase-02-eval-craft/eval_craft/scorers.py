"""Scorers — reference solution, with a calibrated LLM-as-judge."""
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


JudgeFn = Callable[[EvalTask, str], Tuple[bool, str]]


def _grading_prompt(task: EvalTask, answer: str) -> str:
    rubric = f"Reference answer: {task.reference}\n" if task.reference else ""
    if task.keywords:
        rubric += f"Should mention: {', '.join(task.keywords)}\n"
    return (
        "You are a strict grader. Reply with exactly 'PASS' or 'FAIL' on the first line, "
        "then a one-sentence reason.\n\n"
        f"Task: {task.prompt}\n{rubric}\nCandidate answer:\n{answer}\n"
    )


def _default_judge(task: EvalTask, answer: str) -> Tuple[bool, str]:
    """Real LLM judge — lazy-imported so tests/offline need no SDK or key."""
    from openai import OpenAI

    client = OpenAI()
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": _grading_prompt(task, answer)}],
        max_tokens=60,
        temperature=0,
    )
    text = (resp.choices[0].message.content or "").strip()
    passed = text.upper().startswith("PASS")
    rationale = text.split("\n", 1)[1].strip() if "\n" in text else text
    return passed, rationale


def llm_judge(task: EvalTask, answer: str, arm: str = "model", judge_fn: Optional[JudgeFn] = None) -> Grade:
    judge = judge_fn or _default_judge
    passed, rationale = judge(task, answer)
    return Grade(task_id=task.id, arm=arm, passed=passed, score=1.0 if passed else 0.0, rationale=rationale)


def pairwise_judge(task: EvalTask, answer_a: str, answer_b: str, judge_fn: JudgeFn) -> Optional[str]:
    """Return 'A', 'B', or None (tie/inconsistent) using a position-swap control:
    only trust a winner if it wins in BOTH orderings."""
    a_first_wins_a = judge_fn(task, f"[A]\n{answer_a}\n\n[B]\n{answer_b}")[0]
    b_first_wins_a = judge_fn(task, f"[A]\n{answer_b}\n\n[B]\n{answer_a}")[0]
    # a_first: PASS means "A better"; b_first: PASS means the swapped-A (=B) better.
    if a_first_wins_a and not b_first_wins_a:
        return "A"
    if b_first_wins_a and not a_first_wins_a:
        return "B"
    return None
