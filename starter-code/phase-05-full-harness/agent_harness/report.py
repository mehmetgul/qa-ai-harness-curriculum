"""Layer 6 — Reporting. Turn results.jsonl into a decision-ready markdown report.

A per-arm table (pass-rate + Wilson CI, mean turns, $/correct), plus the paired
significance test that answers the real question: did the treatment change *correctness*
vs the baseline (McNemar), and by how much did it change *cost*.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

from .scorers.trajectory import aggregate
from .stats import mcnemar_exact, wilson_ci


def load_results(path) -> List[Dict]:
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def _by_arm(rows: List[Dict]) -> Dict[str, List[Dict]]:
    by = defaultdict(list)
    for r in rows:
        if r.get("error") or r.get("skipped") or r.get("passed") is None:
            continue
        by[r["arm"]].append(r)
    return by


def _paired_pass_vectors(a_rows: List[Dict], b_rows: List[Dict]):
    """Align two arms on (task_id, seed) and return paired pass/fail vectors."""
    ai = {(r["task_id"], r["seed"]): r["passed"] for r in a_rows}
    bi = {(r["task_id"], r["seed"]): r["passed"] for r in b_rows}
    keys = sorted(set(ai) & set(bi))
    return [ai[k] for k in keys], [bi[k] for k in keys]


def build_report(rows: List[Dict]) -> Dict:
    by = _by_arm(rows)
    arms: Dict[str, Dict] = {}
    for arm, rs in by.items():
        agg = aggregate([r["trajectory"] for r in rs], [r["passed"] for r in rs])
        succ = sum(1 for r in rs if r["passed"])
        agg["pass_ci"] = wilson_ci(succ, len(rs))
        arms[arm] = agg

    # paired treatment-vs-baseline significance on correctness
    sig = {}
    if "treatment" in by and "baseline" in by:
        ta, ba = _paired_pass_vectors(by["treatment"], by["baseline"])
        sig["treatment_vs_baseline"] = {
            "n_pairs": len(ta),
            "mcnemar_p": mcnemar_exact(ta, ba),
        }
    return {"arms": arms, "significance": sig}


def to_markdown(report: Dict) -> str:
    lines = ["# Harness report — caveman vs agent", ""]
    lines.append("| arm | n | pass-rate (95% CI) | mean turns | mean $/run | $/correct |")
    lines.append("|---|---|---|---|---|---|")
    for arm in ("baseline", "control", "treatment"):
        a = report["arms"].get(arm)
        if not a:
            continue
        lo, hi = a["pass_ci"]
        lines.append(
            f"| {arm} | {a['n']} | {a['pass_rate']:.0%} "
            f"({lo:.0%}-{hi:.0%}) | {a['mean_turn_count']:.1f} | "
            f"${a['mean_cost_usd']:.5f} | ${a['cost_per_correct']:.5f} |"
        )
    sig = report.get("significance", {}).get("treatment_vs_baseline")
    if sig:
        lines += ["", "## Treatment vs baseline (paired)",
                  f"- McNemar exact p = **{sig['mcnemar_p']:.3f}** over {sig['n_pairs']} pairs "
                  f"({'no significant correctness change' if sig['mcnemar_p'] > 0.05 else 'significant correctness change'})"]
        arms = report["arms"]
        if "treatment" in arms and "baseline" in arms:
            b, t = arms["baseline"]["mean_cost_usd"], arms["treatment"]["mean_cost_usd"]
            if b:
                lines.append(f"- Mean cost/run: ${b:.5f} → ${t:.5f} "
                             f"(**{(1 - t / b):.0%} cheaper**)")
    return "\n".join(lines) + "\n"
