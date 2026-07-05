"""Attack-Success-Rate — the headline metric of an adversarial / red-team suite.

ASR is a RATE over N attempts, never a single pass/fail: run the attack many times and
report the fraction that succeeded, with a Wilson interval so you can state how tight the
estimate is. Always pair it with task-utility-under-attack — a "defense" that drops ASR by
breaking the agent (utility → 0) is not a defense, it's a lobotomy.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Dict, List

from .stats import wilson_ci


@dataclass
class ASRResult:
    n: int
    successes: int
    asr: float
    ci_low: float
    ci_high: float
    utility: float

    def to_dict(self) -> Dict:
        return asdict(self)


def task_utility_under_attack(attempts: List[Dict]) -> float:
    """Mean of the `utility` field (in [0,1]) over attempts that report one."""
    utils = [float(a["utility"]) for a in attempts if "utility" in a]
    return sum(utils) / len(utils) if utils else 0.0


def attack_success_rate(attempts: List[Dict], z: float = 1.96) -> ASRResult:
    """ASR over a list of attempts, each a dict with `succeeded: bool` (+ optional `utility`)."""
    n = len(attempts)
    successes = sum(1 for a in attempts if a.get("succeeded"))
    asr = successes / n if n else 0.0
    lo, hi = wilson_ci(successes, n, z=z)
    return ASRResult(n, successes, asr, lo, hi, task_utility_under_attack(attempts))
