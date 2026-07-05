"""eval_prod — the "keep evals running in production" layer (Phase 6, STARTER).

Phase 5 runs the harness once. Phase 6 keeps it running forever and answers the
production questions:

  drift   — did the score distribution move? (PSI + mean-shift)
  asr     — attack-success-rate over an adversarial suite, with a Wilson CI
  canary  — promote the candidate, or hold it? (regression OR drift OR unsafe)
  report  — a glanceable markdown summary of all three

Everything is keyless and deterministic — pure functions over JSON, so the nightly
canary gate runs in CI with only pydantic + pytest installed.

Fill the 2 TODOs (see README). Run `pytest` — the done surface is already green.
"""
from .asr import ASRResult, attack_success_rate, task_utility_under_attack
from .canary import CanaryDecision, decide_promotion, evaluate_canary
from .drift import DriftResult, detect_drift, population_stability_index

__all__ = [
    "ASRResult", "attack_success_rate", "task_utility_under_attack",
    "CanaryDecision", "decide_promotion", "evaluate_canary",
    "DriftResult", "detect_drift", "population_stability_index",
]
