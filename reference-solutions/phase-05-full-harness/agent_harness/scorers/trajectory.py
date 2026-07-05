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
PRICING_USD_PER_M = {
    "gpt-4o-mini": {"in": 0.15, "out": 0.60},
    "gpt-4o": {"in": 2.50, "out": 10.00},
    "claude-3-5-sonnet-20241022": {"in": 3.00, "out": 15.00},
    "claude-3-5-haiku-20241022": {"in": 0.80, "out": 4.00},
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

    # cost: price is per 1,000,000 tokens; an unknown model costs 0.0 (never crash).
    price = PRICING_USD_PER_M.get(trace.model, {"in": 0.0, "out": 0.0})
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
