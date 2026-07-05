"""Layer 3 — the regression gate: the check that can BLOCK a PR.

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
    # TODO(LAB 2): the regression decision.
    #   - cold start (baseline.n == 0): PASS — nothing to regress against.
    #   - delta = incoming.pass_rate - baseline.pass_rate
    #   - FAIL (passed=False) when  incoming.pass_rate < baseline.pass_rate - tolerance
    #   - otherwise PASS. Always fill `delta` and a human-readable `reason`.
    # Placeholder passes everything (nothing blocks yet) until you implement it:
    return GateDecision(passed=True, reason="TODO: gate not implemented (placeholder passes)", delta=0.0)
