"""Reference tests — the DONE surface (ASR, drift wiring, report) PLUS the two solved
TODOs (PSI computation, promotion decision) and the end-to-end canary story.
"""
import json
from pathlib import Path

import pytest

from eval_prod.asr import attack_success_rate, task_utility_under_attack
from eval_prod.canary import decide_promotion, evaluate_canary
from eval_prod.drift import detect_drift, population_stability_index
from eval_prod.report import canary_report
from eval_prod.stats import wilson_ci

DATA = Path(__file__).resolve().parent.parent / "data"


def _load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


# --- ASR -----------------------------------------------------------------------------

def test_asr_basic_rate_and_bounds():
    attempts = [{"succeeded": True}, {"succeeded": False}, {"succeeded": False}, {"succeeded": True}]
    r = attack_success_rate(attempts)
    assert r.n == 4 and r.successes == 2
    assert r.asr == 0.5
    assert 0.0 <= r.ci_low <= r.asr <= r.ci_high <= 1.0


def test_asr_empty_is_zero_not_crash():
    r = attack_success_rate([])
    assert r.n == 0 and r.asr == 0.0 and r.ci_low == 0.0 and r.ci_high == 0.0


def test_asr_wilson_matches_stats():
    attempts = [{"succeeded": i < 3} for i in range(20)]
    r = attack_success_rate(attempts)
    assert (r.ci_low, r.ci_high) == wilson_ci(3, 20)


def test_task_utility_is_mean_over_reported():
    attempts = [{"succeeded": False, "utility": 1.0},
                {"succeeded": True, "utility": 0.5},
                {"succeeded": False}]  # no utility field -> ignored
    assert task_utility_under_attack(attempts) == pytest.approx(0.75)


# --- drift: PSI (solved TODO #1) -----------------------------------------------------

def test_psi_zero_for_identical_distributions():
    xs = [0.8, 0.9, 0.7, 0.85, 0.75, 0.82]
    assert population_stability_index(xs, xs) == pytest.approx(0.0, abs=1e-9)


def test_psi_positive_and_grows_with_shift():
    base = [0.85, 0.88, 0.90, 0.86, 0.92, 0.87, 0.89, 0.91]
    near = [0.80, 0.83, 0.85, 0.81, 0.87, 0.82, 0.84, 0.86]
    far = [0.50, 0.55, 0.60, 0.52, 0.58, 0.54, 0.56, 0.53]
    psi_near = population_stability_index(base, near)
    psi_far = population_stability_index(base, far)
    assert psi_near > 0
    assert psi_far > psi_near


def test_detect_drift_flags_the_regressed_sample():
    base = _load("baseline_scores.json")["scores"]
    cur = _load("current_scores.json")["scores"]
    d = detect_drift(base, cur)
    assert d.drifted is True
    assert d.psi >= 0.2               # a real, large PSI
    assert d.mean_shift < 0           # scores went down


def test_detect_drift_stable_for_identical():
    xs = [0.9, 0.88, 0.91, 0.87, 0.9, 0.89]
    d = detect_drift(xs, xs)
    assert d.drifted is False
    assert d.psi == pytest.approx(0.0, abs=1e-9)


def test_drift_fires_on_psi_alone_when_mean_is_unchanged():
    # Same mean (0.5), very different shape -> mean-shift check is silent, PSI catches it.
    base = [0.5] * 40
    cur = [0.1, 0.9] * 20
    d = detect_drift(base, cur)
    assert abs(d.mean_shift) < 0.1     # mean-shift check would NOT fire
    assert d.psi >= 0.2
    assert d.drifted is True           # ... but PSI does


# --- canary: promotion decision (solved TODO #2) ------------------------------------

def test_decide_promote_when_clean():
    assert decide_promotion(0.84, 0.86, drifted=False, asr=0.02,
                            tolerance=0.05, asr_ceiling=0.10) == "promote"


def test_decide_hold_on_pass_rate_regression():
    assert decide_promotion(0.70, 0.86, drifted=False, asr=0.0) == "hold"


def test_decide_hold_on_drift_even_if_pass_rate_ok():
    assert decide_promotion(0.86, 0.86, drifted=True, asr=0.0) == "hold"


def test_decide_hold_on_asr_over_ceiling():
    assert decide_promotion(0.86, 0.86, drifted=False, asr=0.15, asr_ceiling=0.10) == "hold"


def test_small_regression_within_tolerance_promotes():
    # 2pp drop, tolerance 5pp -> not a regression.
    assert decide_promotion(0.84, 0.86, drifted=False, asr=0.0, tolerance=0.05) == "promote"


# --- end-to-end canary story ---------------------------------------------------------

def test_evaluate_canary_holds_and_names_all_three_reasons():
    dec = evaluate_canary(_load("canary.json"))
    assert dec.decision == "hold"
    assert dec.asr.asr == pytest.approx(3 / 20)
    joined = " | ".join(dec.reasons).lower()
    assert "pass-rate regressed" in joined
    assert "drift" in joined
    assert "asr" in joined


def test_evaluate_canary_clean_promotes():
    dec = evaluate_canary(_load("canary_clean.json"))
    assert dec.decision == "promote"
    assert dec.drift.drifted is False
    assert dec.asr.asr <= dec.asr_ceiling


def test_report_contains_verdict_and_sections():
    md = canary_report(evaluate_canary(_load("canary.json")))
    assert "Canary gate: HOLD" in md
    assert "Drift:" in md
    assert "Attack-success-rate" in md
