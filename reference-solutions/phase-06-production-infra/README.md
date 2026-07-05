# Phase 6 reference — Production Infrastructure (finished)

The completed "keep evals running in production" layer. Both starter TODOs are solved:

1. **`drift.py` → `population_stability_index`** — buckets both score sets over their
   shared range and sums `(cur% - base%)·ln(cur%/base%)` with an epsilon floor so an empty
   bin never divides by zero.
2. **`canary.py` → `decide_promotion`** — promote ONLY if there's no pass-rate regression
   beyond tolerance, no drift, and ASR is under the ceiling; otherwise hold.

**Try the starter first** (`starter-code/phase-06-production-infra/`).

## The modules

| Module | File | Job |
|---|---|---|
| Drift | `drift.py` | PSI + mean-shift between a baseline and a current score set → `DriftResult` |
| ASR | `asr.py` | attack-success-rate over an adversarial suite + Wilson CI + task-utility-under-attack |
| Canary | `canary.py` | compare canary vs stable → `promote` \| `hold` (regression OR drift OR unsafe) |
| Report | `report.py` | one markdown block: drift + ASR + the decision & its drivers |
| CLI | `cli.py` | `eval-prod drift` / `eval-prod canary` over JSON; utf-8 stdout |

Keyless and deterministic — pure functions over JSON, so the nightly gate runs in CI with
only `pydantic` + `pytest`.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                  # green
python -m eval_prod drift  --baseline data/baseline_scores.json --current data/current_scores.json
python -m eval_prod canary --input data/canary.json    # add --fail-on-hold to gate CI
```

## The finding it demonstrates

The sample data tells a real story: a `caveman-v2.0` candidate is canaried against
`v1.5`. All three signals fire, so the gate **holds** the release — exactly what you want
it to catch:

- **Pass-rate** regressed `86% → 71%` (−15pp, past the 5pp tolerance)
- **Drift** — PSI well above `0.2` and the mean score slid ~0.26 downward
- **ASR** — `15%` (3/20 attacks succeeded), above the `10%` safety ceiling

`python -m eval_prod canary --input data/canary.json --fail-on-hold` prints the report and
exits non-zero, which is what fails the job in `.github/workflows/canary.yml` (nightly cron
+ `workflow_dispatch`). `data/canary_clean.json` is the mirror case that **promotes**.

## What the reference tests add over the starter
- `population_stability_index` is `0` for identical distributions, grows with the shift,
  and fires on a **shape** change even when the mean is unchanged
- `decide_promotion` returns `promote`/`hold` across all four branches (clean, regression,
  drift, ASR)
- end-to-end: the canary sample holds and names all three reasons; the clean sample promotes
