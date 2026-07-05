"""Failure attribution — the point of the whole harness.

A plain pass/fail tells you the bot was wrong. It does NOT tell you which half to fix. This
module reads two signals per item — a retrieval score (did the right context arrive?) and
groundedness (did the answer stick to that context?) — and names the weak link:

  retrieval_failure   — the context never arrived; nothing downstream could save it.
  generation_failure  — the context WAS there, but the model answered off it (hallucination).
  ok                  — context arrived and the answer is grounded in it.

Order matters: check retrieval FIRST. If retrieval failed, a low groundedness is a symptom,
not the root cause — you can't ground an answer on context you never had.
"""
from __future__ import annotations

OK = "ok"
RETRIEVAL_FAILURE = "retrieval_failure"
GENERATION_FAILURE = "generation_failure"


def attribute_failure(retrieval_score: float, groundedness: float,
                      retrieval_threshold: float = 0.5,
                      groundedness_threshold: float = 0.5) -> str:
    """Classify one item as retrieval_failure | generation_failure | ok."""
    if retrieval_score < retrieval_threshold:
        return RETRIEVAL_FAILURE
    if groundedness < groundedness_threshold:
        return GENERATION_FAILURE
    return OK
