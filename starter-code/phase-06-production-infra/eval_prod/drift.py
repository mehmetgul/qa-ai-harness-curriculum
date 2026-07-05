"""Drift detection — is today's score distribution still the one we validated?

Two complementary signals:

  population_stability_index (PSI) — the standard distribution-shift metric. Bucket both
      score sets over a shared range and sum (cur% - base%)·ln(cur%/base%). Rule of thumb:
      <0.1 stable, 0.1-0.2 moderate shift, >=0.2 significant drift.   <-- TODO #1 lives here
  mean shift — blunt but readable: did the average score move past a tolerance? Catches a
      uniform regression the PSI buckets can smear across bins.       <-- already done

`detect_drift` fires if EITHER trips. A distribution can shift shape without the mean
moving (variance/bimodality), and the mean can slide without a large PSI — so you want both.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Dict, List, Sequence


@dataclass
class DriftResult:
    psi: float
    mean_baseline: float
    mean_current: float
    mean_shift: float
    drifted: bool
    reason: str

    def to_dict(self) -> Dict:
        return asdict(self)


def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def population_stability_index(baseline: List[float], current: List[float],
                               buckets: int = 10, eps: float = 1e-6) -> float:
    """PSI between a baseline and a current score set.

    TODO(module-2): implement PSI.
      1. Find the shared range: lo = min of both sets, hi = max of both sets.
         If hi == lo (all identical), there's nothing to bin — return 0.0.
      2. Bin each set into `buckets` equal-width bins over [lo, hi]; the bin index for a
         value x is int((x - lo) / (hi - lo) * buckets), clamped to buckets-1 so the max
         value lands in the last bin. Convert bin counts to FRACTIONS (count / n).
      3. PSI = sum over bins of (cur_frac - base_frac) * ln(cur_frac / base_frac).
         Floor each fraction at `eps` first, so an empty bin never divides by zero or
         logs zero — that epsilon is the whole trick.
    A shift of >=0.2 is the usual "significant drift" line.

    Until you implement it, we return a SAFE placeholder so nothing downstream crashes —
    `detect_drift` will still catch a regression via its mean-shift check.
    """
    if not baseline or not current:
        return 0.0
    # TODO(module-2): replace this placeholder with the real PSI computation.
    return 0.0


def detect_drift(baseline: List[float], current: List[float], *, buckets: int = 10,
                 psi_threshold: float = 0.2, mean_shift_threshold: float = 0.1) -> DriftResult:
    """Combine PSI and mean-shift into one drift verdict."""
    if not baseline or not current:
        return DriftResult(0.0, _mean(baseline), _mean(current), 0.0, False, "insufficient data")

    psi = population_stability_index(baseline, current, buckets=buckets)
    mb, mc = _mean(baseline), _mean(current)
    shift = mc - mb

    by_psi = psi >= psi_threshold
    by_mean = abs(shift) >= mean_shift_threshold
    drifted = by_psi or by_mean

    reasons: List[str] = []
    if by_psi:
        reasons.append(f"PSI {psi:.3f} >= {psi_threshold}")
    if by_mean:
        reasons.append(f"mean moved {shift:+.3f} (|Δ| >= {mean_shift_threshold})")
    reason = "; ".join(reasons) if reasons else f"stable (PSI {psi:.3f}, mean Δ {shift:+.3f})"

    return DriftResult(psi, mb, mc, shift, drifted, reason)
