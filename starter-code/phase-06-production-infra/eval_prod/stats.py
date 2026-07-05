"""Statistics — vendored from Phase 5's `stats.py`.

A production metric needs an interval, not just a point. `wilson_ci` gives a proper
confidence interval for a rate (a pass-rate, an attack-success-rate) — far better behaved
than `p ± 1.96·se` at the extremes (0% and 100%), where you'll live in a safety suite.
"""
from __future__ import annotations

import math
from typing import Tuple


def wilson_ci(successes: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = successes / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return (max(0.0, center - half), min(1.0, center + half))
