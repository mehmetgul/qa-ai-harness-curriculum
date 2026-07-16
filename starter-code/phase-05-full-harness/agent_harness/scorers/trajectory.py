"""Trajectory scoring — HOW efficiently the agent worked (not whether it was right).

These are the metrics that don't exist in a plain LLM eval and where a terse-output skill
shows its value: turns, tokens, $ cost, latency, refusal. Per-run via `compute_trajectory`,
per-arm via `aggregate` (note `cost_per_correct` — the metric that actually goes on a slide).
"""
from __future__ import annotations

import re
import statistics
from typing import Dict, List

from ..trace import Trace

# $ per 1,000,000 tokens. (Some vendors price per 1K — always double-check units.)
#
# ⚠️ THESE PRICES ARE UNVERIFIED PLACEHOLDERS — check them against each provider's live
# pricing page before you publish any cost number, and put the date in your eval card.
# `cost_per_correct` is your headline metric and it comes straight out of this dict. A
# stale price doesn't raise an error; it just makes your headline quietly wrong.
PRICING_USD_PER_M = {
    "gpt-4o-mini": {"in": 0.15, "out": 0.60},
    "gpt-4o": {"in": 2.50, "out": 10.00},
    "claude-sonnet-5": {"in": 3.00, "out": 15.00},
    "claude-haiku-4-5": {"in": 0.80, "out": 4.00},
}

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

    # TODO(lab-4): compute the two lines below for real.
    #   cost_usd — look up trace.model in PRICING_USD_PER_M and combine with t_in / t_out.
    #              price is per 1,000,000 tokens: (t_in*price["in"] + t_out*price["out"]) / 1e6.
    #              An unknown model must not crash the sweep — but it must NOT silently
    #              cost 0.0 either. Fall back to 0.0 AND `warnings.warn(...)` loudly.
    #              Think about why: cost_per_correct is your headline metric, so a silent
    #              zero makes the arm look free and the report will say so, with nothing
    #              anywhere to hint that the number is meaningless.
    #   refused  — True if trace.final_output matches ANY REFUSAL_PATTERNS entry (case-insensitive).
    cost_usd = 0.0      # TODO(lab-4): replace with the real cost
    refused = False     # TODO(lab-4): replace with the real refusal check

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
