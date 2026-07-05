# Add-on reference — Production Eval-in-CI Service (finished)

The completed **online** eval service. Both starter TODOs are solved:

1. **`baseline.py` → `update_baseline`** — the ROLLING baseline: the trailing-window mean of
   the last N GREEN runs (a non-green run is skipped, so one bad PR can't poison the bar).
2. **`gate.py` → `check_gate`** — the regression decision: **fail** (exit-code-worthy) when
   the incoming `pass_rate` drops more than `tolerance` below the rolling baseline.

**Try the starter first.**

Where Phase 3 was an offline gate you ran by hand, this is the **live service**: a rolling
baseline that moves as good runs ship, a PR-blocking gate, a drift monitor with alerting, and
a markdown dashboard — nightly + on every PR.

## Run it (no API keys)

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                 # green — fully offline

# clean run passes the gate (exit 0):
python -m eval_ci gate --run data/incoming.json --history data/history.jsonl

# a regressed run FAILS it (prints ❌, exit 1 -> would block the PR):
python -m eval_ci gate --run data/incoming_regressed.json --history data/history.jsonl

# the dashboard (recent runs, rolling baseline, gate + drift verdict):
python -m eval_ci dashboard --history data/history.jsonl
```

To make your own regression, drop any run's `pass_rate` more than `tolerance` (default 0.05)
below the current baseline (`data/incoming_regressed.json` shows 0.75 vs a ~0.908 baseline).

## The finding it demonstrates

- **Rolling baseline** = mean of the last 5 green runs in `data/history.jsonl` ≈ **90.8%**
  (the one `passed:false` PR run is excluded).
- **Clean run (92%)** → delta +1.2pt → gate ✅ PASS, exit 0.
- **Regressed run (75%)** → delta −15.8pt below baseline−tolerance → gate ❌ FAIL, **exit 1**,
  and the drift monitor fires **HIGH** (the score distribution shifted down, PSI well past 0.25).

## Module map

| Module | Job |
|---|---|
| `store.py` | append-only run history (JSONL); ids are passed in (reproducible) |
| `baseline.py` | rolling baseline — trailing-window mean of the last N green runs |
| `gate.py` | PR-blocking regression gate — `{passed, reason, delta}`, exit 1 on regression |
| `drift.py` | drift monitor — mean shift + PSI over the score distribution + severity alert |
| `dashboard.py` | markdown status page (recent runs, baseline, gate + drift verdict) |
| `cli.py` | `eval-ci gate` / `eval-ci dashboard` (utf-8 stdout for ✅/❌/⚠️) |

## What the reference tests add over the starter
- rolling baseline is the trailing-window mean and **excludes non-green** runs; cold start → 0
- gate **passes** a clean run and **blocks** a regression (`delta < 0`, reason says "regression")
- end-to-end CLI: `gate` exits **0** on the clean run and **1** on the regressed run

`.github/workflows/eval-ci.yml` runs this nightly (schedule) and on every PR; the gate step
exits non-zero on a regression, which **blocks the merge**.
