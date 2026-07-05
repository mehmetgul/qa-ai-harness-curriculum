"""The regression gate: the thing that turns an eval into CI.

Your lab: decide when a run should BLOCK a merge — below its own threshold, or a
regression versus the baseline from `main`.
"""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel

from .report import Report


class GateResult(BaseModel):
    ok: bool
    reasons: List[str] = []


def check_gate(current: Report, baseline: Optional[Report] = None, tolerance: float = 0.0) -> GateResult:
    # TODO(LAB): implement the gate.
    #   - Fail if current.pass_rate < current.threshold.
    #   - If a baseline is given, also fail if
    #       current.pass_rate < baseline.pass_rate - tolerance   (a regression).
    #   - Collect human-readable reason strings; ok = (no reasons).
    raise NotImplementedError("implement check_gate (Phase 3 — the CI regression gate)")
