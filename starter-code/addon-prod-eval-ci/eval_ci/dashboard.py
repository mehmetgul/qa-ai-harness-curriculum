"""Layer 5 — the dashboard: the human-readable status page.

A Grafana/Langfuse-style summary rendered as markdown you can paste into a PR comment or a
runbook: the last few runs, the current rolling baseline, and the gate + drift verdict for
the run under test. This is what a reviewer reads to decide "ship or hold".
"""
from __future__ import annotations

from typing import List, Optional

from .baseline import Baseline
from .drift import DriftReport
from .gate import GateDecision
from .store import RunRecord


def render_dashboard(history: List[RunRecord], baseline: Baseline,
                     incoming: Optional[RunRecord] = None,
                     gate: Optional[GateDecision] = None,
                     drift: Optional[DriftReport] = None,
                     recent: int = 8) -> str:
    lines: List[str] = ["# Eval-in-CI dashboard", ""]

    # headline verdict for the run under test
    if gate is not None:
        lines.append(f"**Gate:** {'✅ PASS' if gate.passed else '❌ FAIL'} — {gate.reason}")
    if drift is not None:
        icon = "✅" if not drift.alert else ("❌" if drift.severity == "high" else "⚠️")
        lines.append(f"**Drift:** {icon} {drift.severity.upper()} — {drift.reason}")
    if gate is not None or drift is not None:
        lines.append("")

    # rolling baseline
    lines += [
        "## Rolling baseline",
        f"- window: last {baseline.window} green runs (n={baseline.n})",
        f"- pass_rate: **{baseline.pass_rate:.1%}**",
        f"- mean cost/run: ${baseline.mean_cost:.5f}",
        "",
    ]

    # recent runs table
    lines += ["## Recent runs", "",
              "| id | label | pass_rate | mean cost | green |",
              "|---|---|---|---|---|"]
    rows = list(history[-recent:])
    if incoming is not None:
        rows.append(incoming)
    for r in rows:
        tag = " (incoming)" if incoming is not None and r is incoming else ""
        green = "✅" if r.passed else "❌"
        lines.append(f"| {r.id}{tag} | {r.label} | {r.pass_rate:.1%} | ${r.mean_cost:.5f} | {green} |")
    lines.append("")
    return "\n".join(lines) + "\n"
