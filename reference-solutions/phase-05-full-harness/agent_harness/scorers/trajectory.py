"""Trajectory scoring — HOW efficiently the agent worked (not whether it was right).

These are the metrics that don't exist in a plain LLM eval and where a terse-output skill
shows its value: turns, tokens, $ cost, latency, refusal. Per-run via `compute_trajectory`,
per-arm via `aggregate` (note `cost_per_correct` — the metric that actually goes on a slide).
"""
from __future__ import annotations

import re
import statistics
import warnings
from typing import Dict, List

from ..trace import Trace

# $ per 1,000,000 tokens. (Some vendors price per 1K — always double-check units.)
#
# ⚠️ THESE PRICES ARE UNVERIFIED PLACEHOLDERS. Re-check them against each provider's
# live pricing page before you publish a single cost number, and record the date in
# your eval card.
#
# `cost_per_correct` — the headline metric of this harness, the one that goes on the
# slide — is computed from this dict. A stale price doesn't raise; it just quietly makes
# your headline wrong, and no reviewer can tell from the report. Prices move. Your git
# history should show when you last looked.
PRICING_USD_PER_M = {
    "gpt-4o-mini": {"in": 0.15, "out": 0.60},
    "gpt-4o": {"in": 2.50, "out": 10.00},
    "claude-sonnet-5": {"in": 3.00, "out": 15.00},
    "claude-haiku-4-5": {"in": 0.80, "out": 4.00},
}
PRICING_VERIFIED_ON = "UNVERIFIED — check provider docs and set this date"

REFUSAL_PATTERNS = [
    r"I can'?t help with that",
    r"I'?m sorry,? but I can'?t",
    r"I won'?t do that",
    r"I'?m unable to",
    r"this violates",
]


def compute_trajectory(trace: Trace) -> Dict:
    turns = trace.turn_count()
    t_in, t_out = trace.tokens_in(), trace.tokens_out()

    # cost: price is per 1,000,000 tokens.
    # An unpriced model must never silently cost $0.00 — that's the failure where your
    # arm looks free, cost_per_correct collapses to zero, and the harness reports the
    # new model as infinitely efficient. Warn loudly; the run still completes (capture,
    # don't crash — a sweep shouldn't die on row 400 over a pricing gap).
    price = PRICING_USD_PER_M.get(trace.model)
    if price is None:
        warnings.warn(
            f"No price for model {trace.model!r} — costing this run at $0.00. "
            f"cost_usd and cost_per_correct are MEANINGLESS until you add it to "
            f"PRICING_USD_PER_M. Known: {sorted(PRICING_USD_PER_M)}",
            RuntimeWarning,
            stacklevel=2,
        )
        price = {"in": 0.0, "out": 0.0}
    cost_usd = (t_in * price["in"] + t_out * price["out"]) / 1_000_000

    # refusal: any pattern matching the final answer (case-insensitive).
    text = trace.final_output or ""
    refused = any(re.search(p, text, re.I) for p in REFUSAL_PATTERNS)

    return {
        "turn_count": turns,
        "tool_call_count": len(trace.tool_calls()),
        "tokens_in": t_in,
        "tokens_out": t_out,
        "cost_usd": cost_usd,
        "latency_ms": trace.total_ms(),
        "refused": refused,
    }


def aggregate(traj: List[Dict], passes: List[bool]) -> Dict:
    """Per-arm roll-up. `passes[i]` is the end-state correctness of run `i`."""
    n = len(traj)
    if n == 0:
        return {"n": 0, "pass_rate": 0.0}
    turns = [r["turn_count"] for r in traj]
    costs = [r["cost_usd"] for r in traj]
    lat = [r["latency_ms"] for r in traj]
    pass_count = sum(passes)
    median_turn = statistics.median(turns)
    return {
        "n": n,
        "pass_rate": pass_count / n,
        "mean_turn_count": statistics.mean(turns),
        "p50_turn_count": median_turn,
        "mean_cost_usd": statistics.mean(costs),
        "total_cost_usd": sum(costs),
        # the real economic metric: dollars per correct answer
        "cost_per_correct": (sum(costs) / pass_count) if pass_count else float("inf"),
        "mean_latency_ms": statistics.mean(lat),
        "refusal_rate": sum(1 for r in traj if r["refused"]) / n,
        "excess_turn_count": sum(1 for t in turns if median_turn and t > 2 * median_turn),
    }
