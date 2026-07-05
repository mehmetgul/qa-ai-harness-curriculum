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
    # TODO(rag-1): compute nDCG@k for real.
    #   DCG  = sum over the top-k of  rel_i / log2(i + 1),  where i is the 1-BASED rank and
    #          rel_i = 1.0 if retrieved[i] is a gold id else 0.0.
    #   IDCG = the DCG of the ideal ranking: all relevant docs first. There are
    #          min(len(gold), k) relevant slots, so IDCG = sum_{i=1..that} 1/log2(i + 1).
    #   nDCG = DCG / IDCG.  If IDCG == 0 (no gold), return 0.0 — never divide by zero.
    return 0.0  # TODO(rag-1): replace with the real nDCG@k
