"""eval_ci — the production Eval-in-CI service (add-on, STARTER).

Turns an eval from an offline experiment into a live gate + monitor:

  store     — append-only run history (JSONL)                         (done)
  baseline  — a ROLLING baseline: trailing-window mean of N green runs (TODO 1)
  gate      — the PR-blocking regression gate (exit 1 on a regression) (TODO 2)
  drift     — a drift monitor (mean shift + PSI) with alerting          (done)
  dashboard — a markdown status page                                    (done)

Fill the 2 TODOs (see README). 100% keyless/offline — `pytest` is green on the done parts.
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
