"""The RAG triad — three lexical checks that localize where a RAG answer goes wrong.

  context_relevance — are the RETRIEVED chunks on-topic for the question?
  groundedness      — is the ANSWER actually supported by those chunks (or made up)?
  answer_relevance  — does the answer address the QUESTION that was asked?

All three are keyless by default: token-overlap with a STOPWORD set removed. The stopword
removal is not optional cosmetics — it's the whole ballgame. Every answer shares "the / is /
of / a" with every chunk, so leaving stopwords in inflates groundedness toward 1.0 and hides
hallucinations. Strip them and only *content* tokens count.

Each metric takes an injectable `judge_fn` hook (a `(target, source) -> float in [0,1]`
scorer) for a future LLM path — pass `openai_semantic_scorer()` to swap the lexical overlap
for a model. Default is `None` -> lexical, so the harness stays offline and deterministic.
"""
from __future__ import annotations

import re
from typing import Callable, List, Optional

# A (target_text, source_text) -> score-in-[0,1] scorer. Lexical by default; LLM if injected.
Scorer = Callable[[str, str], float]

# Common function words. If these counted, every answer would look "grounded" in every
# chunk (they all share "the", "is", "of", ...). Expand this set if a footgun slips through.
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being", "am",
    "of", "in", "on", "at", "to", "for", "and", "or", "but", "with", "by", "from",
    "as", "that", "this", "these", "those", "it", "its", "has", "have", "had",
    "having", "do", "does", "did", "doing", "done", "over", "under", "above",
    "below", "into", "onto", "than", "then", "so", "such", "about", "there",
    "here", "what", "where", "when", "who", "whom", "whose", "how", "which",
    "why", "many", "much", "more", "most", "some", "any", "all", "no", "not",
    "can", "could", "will", "would", "shall", "should", "may", "might", "must",
    "they", "them", "their", "we", "us", "our", "you", "your", "i", "me", "my",
    "he", "him", "his", "she", "her", "if", "out", "up", "off",
}

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def content_tokens(text: str) -> List[str]:
    """Lowercase alphanumeric tokens with stopwords removed."""
    return [t for t in _TOKEN_RE.findall((text or "").lower()) if t not in STOPWORDS]


def _lexical_overlap(target: str, source: str) -> float:
    """Fraction of `target`'s unique content tokens that also appear in `source`."""
    tt = set(content_tokens(target))
    if not tt:
        return 1.0  # nothing contentful to check
    st = set(content_tokens(source))
    return len(tt & st) / len(tt)


def _join(chunks: List[str]) -> str:
    return " ".join(chunks)


def context_relevance(question: str, chunks: List[str],
                      judge_fn: Optional[Scorer] = None) -> float:
    """How much of the QUESTION is covered by the retrieved context (retrieval on-topic-ness)."""
    scorer = judge_fn or _lexical_overlap
    return scorer(question, _join(chunks))


def groundedness(answer: str, chunks: List[str],
                 judge_fn: Optional[Scorer] = None) -> float:
    """Fraction of the ANSWER supported by the retrieved context (low == hallucination)."""
    # TODO(rag-2): compute groundedness for real.
    #   Same token-overlap idea as context_relevance / answer_relevance, but pointed the OTHER
    #   way: target = the answer, source = the joined chunks. Stopwords MUST be removed (that
    #   is what makes a hallucinated answer score LOW instead of being inflated by shared
    #   function words). Respect the judge_fn hook:
    #       scorer = judge_fn or _lexical_overlap
    #       return scorer(answer, _join(chunks))
    return 0.0  # TODO(rag-2): replace with the real groundedness


def answer_relevance(answer: str, question: str,
                     judge_fn: Optional[Scorer] = None) -> float:
    """How much of the QUESTION the answer actually addresses."""
    scorer = judge_fn or _lexical_overlap
    return scorer(question, answer)


def openai_semantic_scorer(model: str = "gpt-4o-mini") -> Scorer:
    """A `judge_fn` that scores (target, source) semantic support via an LLM. Lazy-imports
    openai so the keyless lexical path never needs it. Pass this into any triad metric."""
    def score(target: str, source: str) -> float:
        from openai import OpenAI  # lazy: only the live path needs the SDK
        client = OpenAI()
        prompt = (
            "On a scale from 0.0 to 1.0, how well is TARGET supported by / relevant to "
            "SOURCE? Reply with ONLY the number.\n\n"
            f"TARGET:\n{target}\n\nSOURCE:\n{source}"
        )
        resp = client.chat.completions.create(
            model=model, max_tokens=8,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = (resp.choices[0].message.content or "").strip()
        try:
            return max(0.0, min(1.0, float(raw)))
        except ValueError:
            return 0.0
    return score
