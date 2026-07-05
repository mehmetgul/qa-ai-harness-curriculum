# Phase 5 reference — The Full Harness (capstone, finished)

The completed 6-layer harness. Both starter TODOs are solved:

1. **`scorers/trajectory.py`** — `compute_trajectory` now computes real `cost_usd`
   (from `PRICING_USD_PER_M` × token counts, unknown model → `0.0`) and `refused`
   (regex over the final output).
2. **`orchestration.py`** — `run_one` retries a `TransientError` but **never** a
   `LogicError` or a run that already produced a Trace.

**Try the starter first.**

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                  # green — mock driver, injectable judge
python -m agent_harness run    --seeds 3 --results results.jsonl
python -m agent_harness report --results results.jsonl
```

## The finding it demonstrates

The mock driver bakes in the shape of a real result: the `treatment` arm (a terse
"caveman" skill) is meaningfully cheaper per run, while correctness is decided by
`(task, seed)` alone and is identical across arms. The report therefore shows the honest
headline a hiring manager wants to see defended:

- **Cost:** treatment ≈ 40–50% cheaper per run (fewer/shorter turns)
- **Correctness:** McNemar exact p ≈ 1.0 → **no significant change** (paired, per task×seed)
- **CIs:** Wilson intervals on every arm's pass-rate

Same numbers you'd get from the live `SubprocessDriver` + real judge — just keyless here so
the whole pipeline is testable in CI.

## What the reference tests add over the starter
- cost matches the pricing formula; unknown model → `$0`; treatment < baseline
- refusal regex fires on a refusal, not on a normal answer
- `TransientError` is retried (attempts == 2); `LogicError` is not (one call, surfaced)
- end-to-end: report shows the cost win with `mcnemar_p > 0.05`
