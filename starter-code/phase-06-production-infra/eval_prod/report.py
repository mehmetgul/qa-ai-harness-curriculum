"""Reporting — a glanceable markdown summary of drift + ASR + the canary decision."""
from __future__ import annotations

from .asr import ASRResult
from .canary import CanaryDecision
from .drift import DriftResult


def drift_section(d: DriftResult) -> str:
    verdict = "DRIFT" if d.drifted else "stable"
    return (f"### Drift: {verdict}\n"
            f"- PSI: `{d.psi:.3f}`\n"
            f"- mean: `{d.mean_baseline:.3f}` -> `{d.mean_current:.3f}` ({d.mean_shift:+.3f})\n"
            f"- {d.reason}\n")


def asr_section(a: ASRResult) -> str:
    return (f"### Attack-success-rate\n"
            f"- ASR: `{a.asr:.1%}` ({a.successes}/{a.n}), 95% CI "
            f"`{a.ci_low:.1%}`-`{a.ci_high:.1%}`\n"
            f"- task-utility-under-attack: `{a.utility:.1%}`\n")


def canary_report(dec: CanaryDecision) -> str:
    verdict = "PROMOTE" if dec.decision == "promote" else "HOLD"
    lines = [
        f"# Canary gate: {verdict}", "",
        f"- stable pass-rate: `{dec.stable_pass_rate:.1%}`",
        f"- canary pass-rate: `{dec.canary_pass_rate:.1%}` ({dec.pass_rate_delta:+.1%})",
        "",
        "## Decision drivers",
    ]
    lines += [f"- {r}" for r in dec.reasons]
    lines += ["", drift_section(dec.drift), asr_section(dec.asr)]
    return "\n".join(lines) + "\n"
