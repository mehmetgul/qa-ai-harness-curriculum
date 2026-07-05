"""Layer 2 — the rolling baseline: what "known-good" means RIGHT NOW.

Not a frozen number checked into the repo, but a trailing window: the mean of the last N
GREEN runs. As good runs ship, the bar rises with them; a single bad run never poisons the
baseline because it isn't green (`passed=False`) and is skipped. The gate and the drift
monitor both compare against this.
"""
from __future__ import annotations

import statistics
from typing import List

from pydantic import BaseModel, Field

from .store import RunRecord


class Baseline(BaseModel):
    window: int                    # how many green runs we tried to include
    n: int = 0                     # how many we actually had (cold start -> 0)
    pass_rate: float = 0.0         # trailing-window mean pass_rate
    mean_cost: float = 0.0         # trailing-window mean cost
    scores: List[float] = Field(default_factory=list)  # pooled scores across the window (for drift)


def update_baseline(history: List[RunRecord], window: int = 5) -> Baseline:
    # TODO(LAB 1): the ROLLING baseline.
    #   - keep only GREEN runs (r.passed is True), then take the last `window` of them.
    #   - if none, return Baseline(window=window, n=0)  (cold start).
    #   - otherwise return a Baseline whose:
    #       n         = number of green runs used
    #       pass_rate = mean of their pass_rate     (statistics.mean)
    #       mean_cost = mean of their mean_cost
    #       scores    = every green run's scores pooled into one list (for the drift monitor)
    # Placeholder returns an empty baseline so nothing blocks until you implement it:
    return Baseline(window=window, n=0)


def current_baseline(history: List[RunRecord], window: int = 5) -> float:
    """Convenience: just the current rolling baseline pass_rate (0.0 on a cold start)."""
    return update_baseline(history, window).pass_rate
