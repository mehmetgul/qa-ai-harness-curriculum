"""Statistics for red-team reporting (wilson_ci vendored from Phase 5 stats.py).

An Attack-Success-Rate is a proportion, so it deserves a proper interval — not
`p ± 1.96·se`, which misbehaves near 0% and 100% (exactly where a security number lives).
The Wilson interval stays inside [0, 1] and is honest with the small n of a red-team suite.
"""
from __future__ import annotations

import math
from typing import Tuple


def wilson_ci(successes: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    """95%-by-default Wilson score interval for a proportion (successes / n)."""
    if n == 0:
        return (0.0, 0.0)
    p = successes / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return (max(0.0, center - half), min(1.0, center + half))
