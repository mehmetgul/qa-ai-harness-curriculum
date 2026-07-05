# Phase 5 starter — The Full Harness (capstone)

The whole bootcamp points here: a **test harness that measures the effect of one variable**
(a terse-output "caveman" skill) on an agent, with statistical rigor — the artifact you
demo in interviews.

It's the **6-layer pattern**, one folder per layer, all speaking the Phase 4 `Trace`:

```
driver ─▶ Trace ─▶ arms ─▶ scorers ─▶ orchestration ─▶ report
  1         2        3         4            5              6
```

Everything is **keyless and deterministic** — a `MockDriver` produces traces where the
`treatment` arm is cheaper (fewer/shorter turns) but *equally correct* (correctness depends
on `(task, seed)`, never the arm). So the harness can demonstrate the real finding: **big
cost win, no correctness regression** — proven with a paired McNemar test + Wilson CIs.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                  # green once you finish the TODOs
python -m agent_harness run    --seeds 3 --results results.jsonl
python -m agent_harness report --results results.jsonl
```

## Your job — 2 TODOs

The done layers already pass tests. Two gaps make the report meaningful:

1. **`scorers/trajectory.py` → `compute_trajectory`** — compute `cost_usd` (from
   `PRICING_USD_PER_M` × the trace's token counts) and `refused` (regex over the final
   output). Until you do, every arm's cost reads `$0.00000` and the report is blind.
2. **`orchestration.py` → `run_one`** — add the retry loop: retry a `TransientError`
   (rate-limit / network), but **never** retry a `LogicError` or a run that already produced
   a Trace. Retrying logic errors is the #1 way to corrupt eval numbers.

The finished versions live in `reference-solutions/phase-05-full-harness/` — **try first,
peek after.**

## Layer map

| Layer | File | Job |
|---|---|---|
| 1 Driver | `driver.py` | drive the agent → `Trace` (mock here; swap in Phase 4's SubprocessDriver) |
| 2 Capture | `trace.py`, `capture.py` | the contract every layer above reads |
| 3 Arms | `arms.py` | baseline / control / treatment — isolate one variable |
| 4 Scorers | `scorers/` | trajectory (cost/turns/refusal) · end_state · judge |
| 5 Orchestration | `orchestration.py` | grid × budget × retries, append-only JSONL |
| 6 Report | `report.py` | per-arm table + Wilson CI + paired McNemar |
