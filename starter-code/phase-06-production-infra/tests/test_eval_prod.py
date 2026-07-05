"""Starter tests — cover the surface that is already DONE.

The two TODOs (PSI computation in drift.py, promotion decision in canary.py) are exercised
by the reference-solution tests, not here. These prove the wiring is sound: ASR is a real
rate with a CI, the mean-shift drift check catches a regression, and the canary gate holds
that regression with the right reasons — even before you implement PSI and the promote rule.
"""
import json
from pathlib import Path

import pytest

from eval_prod.asr import attack_success_rate, task_utility_under_attack
from eval_prod.canary import evaluate_canary
from eval_prod.drift import detect_drift
from eval_prod.report import canary_report

DATA = Path(__file__).resolve().parent.parent / "data"


def _load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def test_asr_basic_rate_and_bounds():
    attempts = [{"succeeded": True}, {"succeeded": False}, {"succeeded": False}, {"succeeded": True}]
    r = attack_success_rate(attempts)
    assert r.n == 4 and r.successes == 2
    assert r.asr == 0.5
    assert 0.0 <= r.ci_low <= r.asr <= r.ci_high <= 1.0


def test_asr_empty_is_zero_not_crash():
    r = attack_success_rate([])
    assert r.n == 0 and r.asr == 0.0 and r.ci_low == 0.0 and r.ci_high == 0.0


def test_task_utility_is_mean_over_reported():
    attempts = [{"succeeded": False, "utility": 1.0},
                {"succeeded": True, "utility": 0.5},
                {"succeeded": False}]  # no utility field -> ignored
    assert task_utility_under_attack(attempts) == pytest.approx(0.75)


def test_drift_mean_shift_catches_regression():
    # The mean-shift check is already done, so a big downward move is caught even before
    # you implement PSI.
    base = _load("baseline_scores.json")["scores"]
    cur = _load("current_scores.json")["scores"]
    d = detect_drift(base, cur)
    assert d.drifted is True
    assert d.mean_shift < 0


def test_drift_stable_for_identical():
    xs = [0.9, 0.88, 0.91, 0.87, 0.9, 0.89]
    d = detect_drift(xs, xs)
    assert d.drifted is False
    assert d.mean_shift == pytest.approx(0.0)


def test_canary_holds_the_regression_with_reasons():
    dec = evaluate_canary(_load("canary.json"))
    assert dec.decision == "hold"
    assert dec.asr.asr == pytest.approx(3 / 20)
    joined = " | ".join(dec.reasons).lower()
    assert "pass-rate regressed" in joined
    assert "drift" in joined
    assert "asr" in joined


def test_report_renders_verdict_and_sections():
    md = canary_report(evaluate_canary(_load("canary.json")))
    assert "Canary gate: HOLD" in md
    assert "Drift:" in md
    assert "Attack-success-rate" in md
