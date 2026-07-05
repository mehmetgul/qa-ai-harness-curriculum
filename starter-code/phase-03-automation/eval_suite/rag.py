"""The RAG triad — the three questions that separate a retrieval bug from a generation bug:

  1. context_relevance  — did we retrieve the right context for the question?
  2. groundedness       — is the answer supported by that context (not hallucinated)?
  3. answer_relevance   — does the answer actually address the question?

Your lab: implement the three. Start with cheap lexical-overlap heuristics (below), then
upgrade to an LLM judge. The reference solution shows the heuristic versions.
"""
from __future__ import annotations

from typing import Dict


def _tokens(text: str):
    return {w for w in "".join(c.lower() if c.isalnum() else " " for c in text).split() if len(w) > 2}


def context_relevance(question: str, context: str) -> float:
    # TODO(LAB): fraction of the question's content words covered by the context.
    raise NotImplementedError("implement context_relevance (Phase 3 RAG)")


def groundedness(answer: str, context: str) -> float:
    # TODO(LAB): fraction of the answer's content words supported by the context.
    raise NotImplementedError("implement groundedness (Phase 3 RAG)")


def answer_relevance(question: str, answer: str) -> float:
    # TODO(LAB): fraction of the question's content words addressed by the answer.
    raise NotImplementedError("implement answer_relevance (Phase 3 RAG)")


def rag_triad(question: str, context: str, answer: str) -> Dict[str, float]:
    return {
        "context_relevance": context_relevance(question, context),
        "groundedness": groundedness(answer, context),
        "answer_relevance": answer_relevance(question, answer),
    }
