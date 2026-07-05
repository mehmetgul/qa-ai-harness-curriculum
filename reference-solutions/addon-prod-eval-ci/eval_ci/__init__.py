"""eval_ci — the production Eval-in-CI service (add-on, REFERENCE).

Turns an eval from an offline experiment into a live gate + monitor:

  store     — append-only run history (JSONL)
  baseline  — a ROLLING baseline: trailing-window mean of the last N green runs
  gate      — the PR-blocking regression gate (exit 1 on a drop below baseline - tolerance)
  drift     — a drift monitor (mean shift + PSI over the score distribution) with alerting
  dashboard — a markdown status page (recent runs, baseline, gate + drift verdict)

100% keyless and offline: `pytest` is green with only pydantic + pytest.
"""
from .baseline import Baseline, current_baseline, update_baseline
from .dashboard import render_dashboard
from .drift import DriftReport, check_drift, psi
from .gate import GateDecision, check_gate
from .store import RunRecord, append_run, load_history, load_run

__all__ = [
    "RunRecord", "load_history", "append_run", "load_run",
    "Baseline", "update_baseline", "current_baseline",
    "GateDecision", "check_gate",
    "DriftReport", "check_drift", "psi",
    "render_dashboard",
]
