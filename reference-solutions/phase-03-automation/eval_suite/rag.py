"""The RAG triad — reference solution (deterministic lexical-overlap heuristics).

These heuristics are intentionally simple and testable. In the lab you'd swap each for an
LLM judge — but the *shape* (three separate scores so you can localise the failure) is the
point, and it survives the upgrade.
"""
from __future__ import annotations

from typing import Dict, Set

# Filtering common stopwords keeps the overlap score meaningful — otherwise a shared
# "the meeting is" inflates groundedness even for a hallucinated answer.
_STOP = {
    "the", "and", "for", "are", "was", "were", "has", "have", "had", "with", "that",
    "this", "from", "into", "onto", "you", "your", "our", "its", "his", "her", "their",
    "what", "when", "where", "which", "who", "how", "why", "does", "did", "will",
}


def _tokens(text: str) -> Set[str]:
    words = "".join(c.lower() if c.isalnum() else " " for c in text).split()
    return {w for w in words if len(w) > 2 and w not in _STOP}


def _coverage(needle: str, haystack: str) -> float:
    n = _tokens(needle)
    if not n:
        return 0.0
    h = _tokens(haystack)
    return len(n & h) / len(n)


def context_relevance(question: str, context: str) -> float:
    """How much of the question is covered by the retrieved context?"""
    return _coverage(question, context)


def groundedness(answer: str, context: str) -> float:
    """How much of the answer is supported by the context (vs hallucinated)?"""
    return _coverage(answer, context)


def answer_relevance(question: str, answer: str) -> float:
    """How much of the question does the answer actually address?"""
    return _coverage(question, answer)


def rag_triad(question: str, context: str, answer: str) -> Dict[str, float]:
    return {
        "context_relevance": context_relevance(question, context),
        "groundedness": groundedness(answer, context),
        "answer_relevance": answer_relevance(question, answer),
    }
