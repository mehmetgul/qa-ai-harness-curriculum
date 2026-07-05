"""The regression gate — reference solution."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel

from .report import Report


class GateResult(BaseModel):
    ok: bool
    reasons: List[str] = []


def check_gate(current: Report, baseline: Optional[Report] = None, tolerance: float = 0.0) -> GateResult:
    reasons: List[str] = []
    if current.pass_rate < current.threshold:
        reasons.append(
            f"pass-rate {current.pass_rate:.0%} below threshold {current.threshold:.0%}"
        )
    if baseline is not None and current.pass_rate < baseline.pass_rate - tolerance:
        reasons.append(
            f"regression: {current.pass_rate:.0%} < baseline {baseline.pass_rate:.0%} "
            f"(tolerance {tolerance:.0%})"
        )
    return GateResult(ok=not reasons, reasons=reasons)
