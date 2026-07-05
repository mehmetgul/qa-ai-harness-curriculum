"""Starter tests — cover the DONE modules (store, drift, dashboard) + the CLI wiring.

The two TODOs (rolling baseline, regression gate) are asserted numerically by the
reference-solution tests, not here — so `pytest` is green on a fresh clone while their
placeholders are in place. Drift is tested against a hand-built `Baseline` so it exercises
the real drift code, not the TODO baseline.
"""
from pathlib import Path

from eval_ci.baseline import Baseline, update_baseline
from eval_ci.cli import main
from eval_ci.dashboard import render_dashboard
from eval_ci.drift import check_drift
from eval_ci.gate import GateDecision, check_gate
from eval_ci.store import RunRecord, append_run, load_history

DATA = Path(__file__).resolve().parent.parent / "data"


def _run(rid, pr, scores=None, passed=True):
    return RunRecord(id=rid, label="c", pass_rate=pr, mean_cost=0.01,
                     scores=scores or [], passed=passed)


# ---- store (done) ----
def test_store_append_and_load(tmp_path):
    p = tmp_path / "h.jsonl"
    append_run(p, _run("r1", 0.90, [1.0, 0.8]))
    append_run(p, _run("r2", 0.92, [1.0, 0.9]))
    hist = load_history(p)
    assert [r.id for r in hist] == ["r1", "r2"]
    assert hist[1].pass_rate == 0.92


def test_load_history_missing_is_empty(tmp_path):
    assert load_history(tmp_path / "nope.jsonl") == []


def test_committed_history_loads():
    hist = load_history(DATA / "history.jsonl")
    assert len(hist) >= 3
    assert all(0.0 <= r.pass_rate <= 1.0 for r in hist)


# ---- drift (done) — built against a hand-made Baseline ----
def test_drift_stable_vs_shifted():
    base = Baseline(window=5, n=5, pass_rate=0.9,
                    scores=[1.0, 1.0, 0.9, 1.0, 0.8, 1.0, 0.9, 1.0])
    stable = _run("s", 0.9, [1.0, 1.0, 0.9, 1.0, 0.8, 1.0, 0.9, 1.0])
    shifted = _run("d", 0.7, [0.6, 0.5, 0.7, 0.4, 0.6, 0.5, 0.3, 0.6])
    assert check_drift(stable, base).alert is False
    r = check_drift(shifted, base)
    assert r.alert is True
    assert r.mean_shift < 0


def test_drift_insufficient_data_no_alert():
    assert check_drift(_run("x", 0.9, [1.0]), Baseline(window=5, n=0)).alert is False


# ---- gate returns a decision (numeric behavior asserted in the reference tests) ----
def test_gate_returns_decision():
    d = check_gate(_run("x", 0.9), Baseline(window=5, n=5, pass_rate=0.9))
    assert isinstance(d, GateDecision)


# ---- dashboard (done) ----
def test_dashboard_renders():
    hist = load_history(DATA / "history.jsonl")
    md = render_dashboard(hist, update_baseline(hist, window=5))
    assert "# Eval-in-CI dashboard" in md
    assert "Rolling baseline" in md
    assert "Recent runs" in md


# ---- CLI wiring: a clean run passes (holds for both the placeholder and the finished gate) ----
def test_cli_gate_clean_exits_zero(capsys):
    code = main(["gate", "--run", str(DATA / "incoming.json"),
                 "--history", str(DATA / "history.jsonl")])
    assert code == 0
    assert "gate" in capsys.readouterr().out.lower()
