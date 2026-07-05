"""Reference tests — everything the starter covers, PLUS the two solved TODOs:
the rolling-baseline math and the gate's block-on-regression decision, proven end-to-end
through the CLI (exit 0 on a clean run, exit 1 on a regression).
"""
from pathlib import Path

from eval_ci.baseline import Baseline, current_baseline, update_baseline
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
def test_store_round_trip(tmp_path):
    p = tmp_path / "h.jsonl"
    append_run(p, _run("r1", 0.90))
    append_run(p, _run("r2", 0.92))
    assert [r.pass_rate for r in load_history(p)] == [0.90, 0.92]


def test_load_history_missing_is_empty(tmp_path):
    assert load_history(tmp_path / "nope.jsonl") == []


# ---- TODO 1: rolling baseline ----
def test_rolling_baseline_is_trailing_window_mean():
    hist = [_run(f"r{i}", pr) for i, pr in enumerate([0.50, 0.60, 0.90, 0.92, 0.88])]
    b = update_baseline(hist, window=3)
    assert b.n == 3
    assert abs(b.pass_rate - (0.90 + 0.92 + 0.88) / 3) < 1e-9   # ignores the older 0.50/0.60


def test_rolling_baseline_excludes_non_green():
    hist = [_run("r1", 0.90), _run("bad", 0.20, passed=False), _run("r2", 0.92)]
    b = update_baseline(hist, window=5)
    assert b.n == 2
    assert abs(b.pass_rate - 0.91) < 1e-9


def test_rolling_baseline_cold_start():
    assert update_baseline([], window=5).n == 0
    assert current_baseline([], window=5) == 0.0


def test_committed_history_baseline():
    b = update_baseline(load_history(DATA / "history.jsonl"), window=5)
    assert b.n == 5                                # the one non-green run is excluded
    assert abs(b.pass_rate - 0.908) < 1e-9


# ---- TODO 2: regression gate ----
def test_gate_passes_clean_run():
    d = check_gate(_run("x", 0.92), Baseline(window=5, n=5, pass_rate=0.90), tolerance=0.05)
    assert isinstance(d, GateDecision) and d.passed is True and d.delta > 0


def test_gate_blocks_regression():
    d = check_gate(_run("x", 0.75), Baseline(window=5, n=5, pass_rate=0.90), tolerance=0.05)
    assert d.passed is False
    assert d.delta < 0
    assert "regression" in d.reason


def test_gate_cold_start_never_blocks():
    assert check_gate(_run("x", 0.10), Baseline(window=5, n=0)).passed is True


# ---- drift (done) ----
def test_drift_stable_no_alert():
    base = Baseline(window=5, n=5, pass_rate=0.9,
                    scores=[1.0, 1.0, 0.9, 1.0, 0.8, 1.0, 0.9, 1.0])
    assert check_drift(_run("s", 0.9, [1.0, 1.0, 0.9, 1.0, 0.8, 1.0, 0.9, 1.0]), base).alert is False


def test_drift_alerts_on_distribution_shift():
    base = Baseline(window=5, n=5, pass_rate=0.9,
                    scores=[1.0, 1.0, 0.9, 1.0, 0.8, 1.0, 0.9, 1.0])
    r = check_drift(_run("d", 0.7, [0.6, 0.5, 0.7, 0.4, 0.6, 0.5, 0.3, 0.6]), base)
    assert r.alert is True
    assert r.severity in {"medium", "high"}
    assert r.mean_shift < 0


def test_drift_insufficient_data_no_alert():
    assert check_drift(_run("x", 0.9, [1.0]), Baseline(window=5, n=0)).alert is False


# ---- dashboard (done) ----
def test_dashboard_renders():
    hist = load_history(DATA / "history.jsonl")
    md = render_dashboard(hist, update_baseline(hist, window=5))
    assert "# Eval-in-CI dashboard" in md
    assert "Rolling baseline" in md
    assert "Recent runs" in md


# ---- end-to-end CLI exit codes ----
def test_cli_gate_clean_exits_zero():
    assert main(["gate", "--run", str(DATA / "incoming.json"),
                 "--history", str(DATA / "history.jsonl")]) == 0


def test_cli_gate_regression_exits_one():
    assert main(["gate", "--run", str(DATA / "incoming_regressed.json"),
                 "--history", str(DATA / "history.jsonl")]) == 1


def test_cli_dashboard_runs(capsys):
    assert main(["dashboard", "--history", str(DATA / "history.jsonl")]) == 0
    assert "dashboard" in capsys.readouterr().out.lower()
