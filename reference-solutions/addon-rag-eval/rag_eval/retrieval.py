"""Retrieval metrics — is the RIGHT context reaching the model?

Every function scores one query: a ranked list of retrieved doc ids vs the set of gold
(relevant) ids. These are rank-aware — retrieving the right doc at position 1 is worth more
than at position 5 — which is exactly what nDCG captures and plain precision/recall miss.

The report averages each metric across all queries (so mean-of-`mrr` is the classic MRR).
"""
from __future__ import annotations

import math
from typing import Iterable, List


def precision_at_k(retrieved: List[str], gold_ids: Iterable[str], k: int) -> float:
    """Fraction of the top-k retrieved docs that are relevant."""
    if k <= 0:
        return 0.0
    gold = set(gold_ids)
    topk = retrieved[:k]
    hits = sum(1 for d in topk if d in gold)
    return hits / k


def recall_at_k(retrieved: List[str], gold_ids: Iterable[str], k: int) -> float:
    """Fraction of the relevant docs that made it into the top-k."""
    gold = set(gold_ids)
    if not gold:
        return 0.0
    topk = set(retrieved[:k])
    return sum(1 for d in gold if d in topk) / len(gold)


def mrr(retrieved: List[str], gold_ids: Iterable[str]) -> float:
    """Reciprocal rank of the FIRST relevant doc (0 if none). Mean over queries = MRR."""
    gold = set(gold_ids)
    for rank, d in enumerate(retrieved, start=1):
        if d in gold:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(retrieved: List[str], gold_ids: Iterable[str], k: int) -> float:
    """Normalized Discounted Cumulative Gain over the top-k (rank-aware retrieval quality)."""
    gold = set(gold_ids)
    # DCG: reward a relevant doc, discounted by its (1-based) rank position.
    dcg = 0.0
    for i, doc in enumerate(retrieved[:k], start=1):
        rel = 1.0 if doc in gold else 0.0
        dcg += rel / math.log2(i + 1)
    # IDCG: the ideal ranking puts all relevant docs first (min(len(gold), k) of them).
    ideal_hits = min(len(gold), k)
    idcg = sum(1.0 / math.log2(i + 1) for i in range(1, ideal_hits + 1))
    return dcg / idcg if idcg > 0 else 0.0
