"""Paired statistics — reference solution (McNemar's exact test implemented)."""
from __future__ import annotations

import math
from typing import List, Tuple

from .schema import Grade


def pass_rate(grades: List[Grade]) -> float:
    return (sum(1 for g in grades if g.passed) / len(grades)) if grades else 0.0


def wilson_ci(passes: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = passes / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def discordant_pairs(control: List[Grade], treatment: List[Grade]) -> Tuple[int, int]:
    ct = {g.task_id: g.passed for g in control}
    tr = {g.task_id: g.passed for g in treatment}
    b = c = 0
    for tid in ct.keys() & tr.keys():
        if ct[tid] and not tr[tid]:
            b += 1
        elif not ct[tid] and tr[tid]:
            c += 1
    return b, c


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact-binomial p-value for discordant counts b, c.

    Under H0 each of the (b + c) discordant pairs is a fair coin flip, so the number
    favouring one arm ~ Binomial(n, 0.5). Small-sample-correct (no chi-square approximation).
    """
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return min(1.0, 2 * tail)
