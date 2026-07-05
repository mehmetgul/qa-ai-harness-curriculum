"""Layer 3 — the regression gate: the check that can BLOCK a PR (reference solution).

The single decision CI makes on every run: did pass_rate drop more than `tolerance` below
the rolling baseline? If so the gate fails and the CLI exits non-zero, so the PR can't merge.
A cold start (no baseline yet) never blocks — there is nothing to regress against.
"""
from __future__ import annotations

from pydantic import BaseModel

from .baseline import Baseline
from .store import RunRecord


class GateDecision(BaseModel):
    passed: bool
    reason: str = ""
    delta: float = 0.0   # incoming.pass_rate - baseline.pass_rate (negative == worse)


def check_gate(incoming: RunRecord, baseline: Baseline, tolerance: float = 0.05) -> GateDecision:
    if baseline.n == 0:
        return GateDecision(passed=True, delta=0.0,
                            reason="no baseline yet (cold start) — nothing to regress against")

    delta = incoming.pass_rate - baseline.pass_rate
    floor = baseline.pass_rate - tolerance
    if incoming.pass_rate < floor:
        return GateDecision(
            passed=False, delta=delta,
            reason=(f"regression: pass_rate {incoming.pass_rate:.1%} < baseline "
                    f"{baseline.pass_rate:.1%} - tolerance {tolerance:.1%} = {floor:.1%} "
                    f"(delta {delta:+.1%})"))
    return GateDecision(
        passed=True, delta=delta,
        reason=(f"pass_rate {incoming.pass_rate:.1%} within tolerance of baseline "
                f"{baseline.pass_rate:.1%} (delta {delta:+.1%})"))
