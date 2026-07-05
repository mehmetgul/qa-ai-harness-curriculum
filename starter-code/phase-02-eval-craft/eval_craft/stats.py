"""The statistics that make a pass-rate delta believable.

`pass_rate` + `wilson_ci` are done. `mcnemar_exact` is your lab: when you compare two
arms on the SAME tasks, a naive z-test is wrong (the samples are paired). McNemar's test
looks only at the tasks where the arms DISAGREE — that's the honest signal.
"""
from __future__ import annotations

import math
from typing import List, Tuple

from .schema import Grade


def pass_rate(grades: List[Grade]) -> float:
    return (sum(1 for g in grades if g.passed) / len(grades)) if grades else 0.0


def wilson_ci(passes: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    """Wilson score interval — a sane CI for a proportion, even with small n."""
    if n == 0:
        return (0.0, 0.0)
    p = passes / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def discordant_pairs(control: List[Grade], treatment: List[Grade]) -> Tuple[int, int]:
    """(b, c): b = control passed & treatment failed; c = control failed & treatment passed."""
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
    # TODO(LAB): return the two-sided exact-binomial p-value for discordant counts b, c.
    #   Hint: under H0 each discordant pair is a coin flip; p = 2 * P(X <= min(b,c))
    #   with X ~ Binomial(b + c, 0.5), capped at 1.0. Use math.comb.
    raise NotImplementedError("implement McNemar's exact test (Phase 2)")
