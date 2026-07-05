# agent-harness — agent memory

> Loaded into every session. Short, factual, current. (Worked example for the QA harness.)

## What this repo is
A test harness that measures the effect of a system-prompt skill on a coding agent, with
statistical rigor (arms, trajectory + end-state scorers, paired significance).

## Stack & commands
- Language / runtime: Python 3.11
- Install: `pip install -e .`
- Test: `pytest -q`   ← run this before claiming done; it must be green
- Run a sweep: `python -m agent_harness run --seeds 3 --results results.jsonl`
- Report: `python -m agent_harness report --results results.jsonl`

## Conventions (these win ties)
- Simplicity first — smallest change that fully solves the problem.
- The offline/mock path must always work: real SDKs are lazy-imported; `pytest` stays keyless.
- Never retry a logic error (a wrong answer is data, not infra noise) — only transient errors.
- Every CLI that prints emoji reconfigures stdout to utf-8 (Windows cp1252 safety).
- No `datetime.now()` / unseeded randomness in the harness — runs must reproduce.

## Guardrails
- Never paste or commit secrets. Keys live in `.env` (see `.env.example`); the
  `block-secrets` PreToolUse hook enforces this.
- Do not push to `main`; branch first and open a PR.
- Ask before destructive or outward-facing actions.

## Where things live
- `agent_harness/`        — the 6-layer package (driver → trace → arms → scorers → orchestration → report)
- `agent_harness/scorers/`— trajectory, end_state, judge
- `tests/`                — keyless tests; the mock driver bakes in the effect under test
