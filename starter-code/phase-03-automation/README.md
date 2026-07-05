# Phase 3 starter — Eval Automation

Wraps evals in a runnable **suite** with a JSON report, a **CI regression gate**, and the
**RAG triad**. The runner + report + CI workflow are done; your lab implements the gate and
the triad.

## Run it (no API keys)

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                 # passes on a clean clone
python -m eval_suite run  --suite data/suite.json      # prints report, writes results.json
python -m eval_suite gate --current results.json --baseline baselines/main.json   # after you implement it
```

## Your lab (the `TODO`s)
1. `gate.check_gate` — fail below threshold, and fail on a regression vs the baseline.
2. `rag.context_relevance / groundedness / answer_relevance` — the RAG triad (start with
   lexical-overlap heuristics; upgrade to a judge).

The included `.github/workflows/evals.yml` runs the suite on every PR and **blocks the merge**
when the gate fails. Finished version in `reference-solutions/phase-03-automation/`.

## Files
```
eval_suite/
├── task.py     # EvalCase, Suite (done)
├── runner.py   # run_suite — capture-don't-crash (done)
├── report.py   # Report + markdown + save/load JSON (done)
├── models.py   # offline model + keyword scorer (done)
├── gate.py     # check_gate (TODO)   ← lab
├── rag.py      # RAG triad (TODO)     ← lab
└── cli.py      # run / gate verbs
.github/workflows/evals.yml   # CI: run + gate + upload report
data/suite.json · baselines/main.json · tests/test_suite.py
```
