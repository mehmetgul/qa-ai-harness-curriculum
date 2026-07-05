# Case study — Production eval-in-CI service

## Headline
Wired evals into CI so regressions are caught automatically: the gate **blocked a 9-point
pass-rate drop** (81% → 72%) on a PR before it merged, and the drift monitor flagged the
score shift the same night.

## Problem
Offline evals catch regressions only if someone remembers to run them. The team wanted the
harness to run itself — nightly and on every PR — and to *block* a regression, not just log it.

## Approach
- An append-only run history (JSONL) feeds a **rolling baseline** (trailing mean of the last
  N green runs) — the baseline moves with the project instead of being a stale constant.
- A **regression gate** fails the CI job (exit 1) when an incoming run drops more than the
  tolerance below the rolling baseline; a **drift monitor** (PSI/mean-shift) alerts on
  distribution changes even when the headline pass-rate looks fine.
- A markdown **dashboard** summarizes recent runs, current baseline, gate status, and drift.
- Wired into GitHub Actions: nightly schedule + PR trigger.

## Result
| Event | Outcome |
|---|---|
| Clean PR | gate PASS, merged |
| Regressed PR (81%→72%) | gate **FAIL (exit 1)**, PR blocked |
| Score drift (no pass-rate change) | drift alert fired |

## Trade-offs & limitations
- The rolling baseline can absorb a slow, real decline if the window is too long — I tuned
  the window and document the assumption.
- Gate tolerance is a policy choice; too tight → flaky CI, too loose → misses small regressions.

## Links
- Repo: https://github.com/alexrivera/eval-ci
- Reproduction: `python -m eval_ci gate --run data/incoming.json --history data/history.jsonl`
