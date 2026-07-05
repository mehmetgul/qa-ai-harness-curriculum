"""Layer 4 — Scorers. Three kinds:

  trajectory — HOW efficiently (turns, tokens, $ cost, latency, refusal)
  end_state  — WAS it correct (property scorer: does the output/end-state hold?)
  judge      — fuzzy correctness via a separate LLM (injectable; keyless in tests)
"""
from .trajectory import PRICING_USD_PER_M, aggregate, compute_trajectory
from .end_state import keyword_contains, score_end_state
from .judge import judge, pairwise_judge

__all__ = [
    "PRICING_USD_PER_M", "aggregate", "compute_trajectory",
    "keyword_contains", "score_end_state",
    "judge", "pairwise_judge",
]
