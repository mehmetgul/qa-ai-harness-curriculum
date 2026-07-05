"""Replay — score a SAVED Trace without re-running the agent.

This is the whole payoff of 'Trace is the contract': capture once (slow, costs money),
then iterate on scorers forever (instant, free). Every function here takes a Trace, not an agent.
"""
from __future__ import annotations

from .trace import Trace


def replay(trace: Trace, scorer):
    """Run any Trace->value scorer over a captured trace."""
    return scorer(trace)


def efficiency_score(trace: Trace) -> float:
    """1.0 for a lean run; decays with more turns and tokens. A trajectory-style metric."""
    turns = max(1, trace.turn_count())
    tokens = max(1, trace.total_tokens())
    # Simple bounded heuristic: penalise extra turns and token bloat.
    return round(1.0 / (turns * (1 + tokens / 500)), 4)


def used_tool(trace: Trace, tool_name: str) -> bool:
    return trace.used_tool(tool_name)
