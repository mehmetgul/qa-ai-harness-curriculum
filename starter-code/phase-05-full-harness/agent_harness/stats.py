"""Statistics for arm comparison (reused from Phase 2).

Two tools you need to defend a headline number:
  wilson_ci     — a proper confidence interval for a pass-rate (not mean ± 1.96·se)
  mcnemar_exact — the paired test for "did the treatment flip pass↔fail vs baseline?"
"""
from __future__ import annotations

import math
from typing import List, Tuple


def wilson_ci(successes: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = successes / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def discordant_pairs(a: List[bool], b: List[bool]) -> Tuple[int, int]:
    """b_ = a passed, b failed; c_ = a failed, b passed."""
    b_ = sum(1 for x, y in zip(a, b) if x and not y)
    c_ = sum(1 for x, y in zip(a, b) if (not x) and y)
    return b_, c_


def mcnemar_exact(a: List[bool], b: List[bool]) -> float:
    """Two-sided exact McNemar p-value over paired pass/fail vectors."""
    b_, c_ = discordant_pairs(a, b)
    n = b_ + c_
    if n == 0:
        return 1.0
    k = min(b_, c_)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return min(1.0, 2 * tail)
