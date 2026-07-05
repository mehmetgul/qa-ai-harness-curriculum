"""Layer 2 — the rolling baseline: what "known-good" means RIGHT NOW (reference solution).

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
    """Rolling baseline = trailing-window mean over the last `window` GREEN runs."""
    green = [r for r in history if r.passed][-window:]
    if not green:
        return Baseline(window=window, n=0)
    pooled: List[float] = []
    for r in green:
        pooled.extend(r.scores)
    return Baseline(
        window=window,
        n=len(green),
        pass_rate=statistics.mean(r.pass_rate for r in green),
        mean_cost=statistics.mean(r.mean_cost for r in green),
        scores=pooled,
    )


def current_baseline(history: List[RunRecord], window: int = 5) -> float:
    """Convenience: just the current rolling baseline pass_rate (0.0 on a cold start)."""
    return update_baseline(history, window).pass_rate
