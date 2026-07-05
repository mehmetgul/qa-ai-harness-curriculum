"""Layer 4 — the drift monitor: silent quality erosion, not a hard cliff.

The gate catches a sharp pass_rate drop. Drift is subtler: the *distribution* of per-case
scores shifting run-over-run even while pass_rate still looks fine. We compare the incoming
run's scores against the pooled baseline window with a mean shift and a PSI (Population
Stability Index), then raise a severity-tagged `alert` — the signal you'd wire to Slack /
PagerDuty in production. Errors are data: too little history -> no alert, never a crash.
"""
from __future__ import annotations

import math
import statistics
from typing import List

from pydantic import BaseModel

from .baseline import Baseline
from .store import RunRecord

# PSI rule of thumb: <0.1 stable, 0.1-0.25 moderate shift, >0.25 significant shift.
PSI_MODERATE = 0.1
PSI_SIGNIFICANT = 0.25
MEAN_SHIFT_ALERT = 0.1   # a >=0.10 drop in mean score alerts on its own


class DriftReport(BaseModel):
    alert: bool = False
    severity: str = "none"      # none | low | medium | high
    mean_shift: float = 0.0     # incoming mean score - baseline mean score
    psi: float = 0.0
    reason: str = ""


def _hist(values: List[float], edges: List[float]) -> List[float]:
    """Proportion of `values` in each [edge, next_edge) bin (last bin closed on the right)."""
    n = len(values)
    counts = [0] * (len(edges) - 1)
    for v in values:
        for i in range(len(edges) - 1):
            lo, hi = edges[i], edges[i + 1]
            if (lo <= v < hi) or (i == len(edges) - 2 and v == hi):
                counts[i] += 1
                break
    return [c / n for c in counts]


def psi(baseline_scores: List[float], incoming_scores: List[float], bins: int = 5) -> float:
    """Population Stability Index over [0,1] scores. 0 == identical distributions."""
    if not baseline_scores or not incoming_scores:
        return 0.0
    edges = [i / bins for i in range(bins + 1)]
    b = _hist(baseline_scores, edges)
    c = _hist(incoming_scores, edges)
    eps = 1e-6
    total = 0.0
    for bi, ci in zip(b, c):
        bi, ci = max(bi, eps), max(ci, eps)
        total += (ci - bi) * math.log(ci / bi)
    return total


def check_drift(incoming: RunRecord, baseline: Baseline, bins: int = 5) -> DriftReport:
    if baseline.n == 0 or not baseline.scores or not incoming.scores:
        return DriftReport(reason="insufficient data for drift (need a baseline window + scores)")

    b_mean = statistics.mean(baseline.scores)
    i_mean = statistics.mean(incoming.scores)
    mean_shift = i_mean - b_mean
    p = psi(baseline.scores, incoming.scores, bins=bins)

    if p >= PSI_SIGNIFICANT:
        severity = "high"
    elif p >= PSI_MODERATE:
        severity = "medium"
    elif abs(mean_shift) >= MEAN_SHIFT_ALERT:
        severity = "low"
    else:
        severity = "none"

    reason = (f"PSI {p:.3f} ({'stable' if p < PSI_MODERATE else 'shifted'}); "
              f"mean score {b_mean:.2f} -> {i_mean:.2f} ({mean_shift:+.2f})")
    return DriftReport(alert=severity != "none", severity=severity,
                       mean_shift=mean_shift, psi=p, reason=reason)
