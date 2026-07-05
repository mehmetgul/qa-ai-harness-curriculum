# Phase 6 starter — Production Infrastructure

Phase 5's harness runs once. **Phase 6 keeps it running forever.** This is the
"production quality-assurance" layer: nightly canaries, drift detection, an adversarial
attack-success-rate, and a gate that decides whether a candidate is safe to promote.

Everything is **keyless and deterministic** — pure functions over JSON, so the nightly
gate runs in CI (and `pytest`) with only `pydantic` + `pytest` installed.

```
scores ──▶ drift (PSI + mean-shift) ─┐
attacks ─▶ asr (rate + Wilson CI) ───┼─▶ canary gate ─▶ promote | hold ─▶ report
pass-rate ───────────────────────────┘
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                  # green — the done surface is tested
python -m eval_prod drift  --baseline data/baseline_scores.json --current data/current_scores.json
python -m eval_prod canary --input data/canary.json    # add --fail-on-hold to gate CI
```

## Your job — 2 TODOs

The done modules already pass tests. Two gaps make the gate real:

1. **`drift.py` → `population_stability_index`** — compute PSI: bucket both score sets over
   their shared range and sum `(cur% - base%)·ln(cur%/base%)`, flooring each fraction at a
   small epsilon so an empty bin never divides by zero. Until you do, PSI reads `0.0` and
   drift is caught by the mean-shift check alone (so `pytest` is still green).
2. **`canary.py` → `decide_promotion`** — the promote/hold rule: promote ONLY if there's no
   pass-rate regression beyond tolerance **and** no drift **and** ASR is under the ceiling.
   The stub returns `"hold"` (a safe default — never auto-ship an unfinished gate).

The finished versions live in `reference-solutions/phase-06-production-infra/` — **try
first, peek after.**

## The story the sample data tells

`data/canary.json` canaries a `caveman-v2.0` candidate against `v1.5`. It's a deliberate
regression: pass-rate `86% → 71%`, scores shifted down, and `3/20` attacks succeed
(ASR 15%). The gate should **hold** — and the report already names all three drivers, even
with the TODOs stubbed. Finishing TODO #1 puts a real PSI number on the drift; finishing
TODO #2 makes the `hold` verdict come from the rule instead of the safe default (and lets a
*clean* candidate actually `promote`).

## Module map

| Module | File | Job |
|---|---|---|
| Drift | `drift.py` | PSI + mean-shift between a baseline and a current score set → `DriftResult` |
| ASR | `asr.py` | attack-success-rate + Wilson CI + task-utility-under-attack |
| Canary | `canary.py` | compare canary vs stable → `promote` \| `hold` |
| Report | `report.py` | one markdown block: drift + ASR + the decision & its drivers |
| CLI | `cli.py` | `eval-prod drift` / `eval-prod canary` over JSON; utf-8 stdout |
| CI | `.github/workflows/canary.yml` | nightly cron + dispatch → pytest, then fail the job on `hold` |
