"""A trivial offline 'model' + a keyword scorer, so the suite runs with no API keys.
Swap these for a real model call and a real scorer (or the RAG triad) in the lab.
"""
from __future__ import annotations

from .task import EvalCase


def keyword_model(case: EvalCase) -> str:
    """Stand-in model: answers with the target, else its keywords, else the context."""
    return case.target or " ".join(case.keywords) or (case.context or "")


def keyword_scorer(case: EvalCase, answer: str) -> float:
    a = answer.lower()
    if case.keywords:
        hits = sum(1 for k in case.keywords if k.lower() in a)
        return hits / len(case.keywords)
    if case.target:
        return 1.0 if case.target.lower() in a else 0.0
    return 0.0
