---
name: run-evals
description: Run the project's eval suite and report pass-rate + any regressions. Use when the user asks to "run the evals", check quality before a PR, or verify a change didn't regress the agent.
---

# Run evals

A reusable procedure the agent can invoke by name. Fill the [BRACKETS] for your repo.

## Steps
1. Ensure deps are installed: `[install command]`.
2. Run the suite: `[e.g. python -m eval_suite run --data data/suite.json --out results.json]`.
3. Check the gate: `[e.g. python -m eval_suite gate --results results.json --baseline baselines/main.json]`.
4. Summarize: report pass-rate, any tasks that regressed vs baseline, and the exit code.
5. If the gate failed, do NOT claim success — surface the failing tasks.

## Notes
- [Where the baseline lives and when to update it.]
- [Cost/time budget, if the suite hits real APIs.]

<!-- TODO: replace the bracketed commands with your project's real eval commands. A skill is
     just a documented, named runbook the agent reuses instead of you re-explaining it. -->
