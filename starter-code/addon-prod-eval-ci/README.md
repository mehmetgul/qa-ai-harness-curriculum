# Add-on starter — Production Eval-in-CI Service

The question this answers: **how do you catch a regression or drift the moment it ships —
automatically?** Not an offline experiment you re-run by hand (that was Phase 3), but a live
**service**: a rolling baseline that moves as good runs ship, a PR-blocking regression gate, a
drift monitor with alerting, and a markdown dashboard — nightly + on every PR.

```
store ─▶ baseline ─▶ gate ─▶ (drift) ─▶ dashboard
 run       rolling    block     alert       status
history    window    the PR   on shift      page
```

Everything is **keyless and offline**: a `RunRecord` history (JSONL) drives the whole thing, so
`pytest` is green with only `pydantic` + `pytest`.

## Run it (no API keys)

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                 # green once you finish the 2 TODOs

python -m eval_ci gate --run data/incoming.json --history data/history.jsonl
python -m eval_ci gate --run data/incoming_regressed.json --history data/history.jsonl  # should exit 1
python -m eval_ci dashboard --history data/history.jsonl
```

## Your job — 2 TODOs

The done layers (store, drift, dashboard, CLI) already pass tests. Two gaps make the gate real —
until you fill them, **nothing blocks and the baseline reads 0%**:

1. **`baseline.py` → `update_baseline`** — the ROLLING baseline: the trailing-window mean of the
   last N **green** runs (`passed=True`; a non-green run is skipped so one bad PR can't poison the
   bar). Placeholder returns an empty baseline (`n=0`).
2. **`gate.py` → `check_gate`** — the regression decision: **fail** when the incoming `pass_rate`
   drops more than `tolerance` below the rolling baseline. Placeholder returns `passed=True`, so
   right now even `data/incoming_regressed.json` sails through (exit 0). Finish it and it exits 1.

Demonstrate the finding: `data/incoming.json` (92%) passes the gate; `data/incoming_regressed.json`
(75%, vs a ~90.8% baseline) **fails it and exits 1** — and the dashboard shows the drop. To make
your own regression, drop any run's `pass_rate` more than `tolerance` (default 0.05) below the
current baseline.

The finished versions live in `reference-solutions/addon-prod-eval-ci/` — **try first, peek after.**

## Module map

| Module | File | Job |
|---|---|---|
| Store | `store.py` | append-only run history (JSONL); ids are passed in (reproducible) — done |
| Baseline | `baseline.py` | rolling baseline — trailing-window mean of the last N green runs — **TODO 1** |
| Gate | `gate.py` | PR-blocking regression gate — `{passed, reason, delta}`, exit 1 — **TODO 2** |
| Drift | `drift.py` | drift monitor — mean shift + PSI over the score distribution + alert — done |
| Dashboard | `dashboard.py` | markdown status page (recent runs, baseline, gate + drift) — done |
| CLI | `cli.py` | `eval-ci gate` / `eval-ci dashboard` (utf-8 stdout for ✅/❌/⚠️) — done |

`.github/workflows/eval-ci.yml` runs this nightly (schedule) and on every PR; the gate step exits
non-zero on a regression, which **blocks the merge** (once you implement it).
