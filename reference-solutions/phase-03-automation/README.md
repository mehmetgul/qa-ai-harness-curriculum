# Phase 3 reference — Eval Automation (finished)

Completed version with the **regression gate** and the **RAG triad** implemented. **Try the
starter first.**

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                 # green, no keys
python -m eval_suite run  --suite data/suite.json      # writes results.json
python -m eval_suite gate --current results.json --baseline baselines/main.json
```

## What's implemented over the starter
- `gate.check_gate` — blocks a merge when the suite is below its threshold **or** regresses
  past `tolerance` versus the baseline from `main`. Exit code drives the CI step.
- `rag.{context_relevance, groundedness, answer_relevance}` — deterministic lexical-overlap
  heuristics (swap for an LLM judge later). Three separate scores so you can tell a
  *retrieval* miss from a *generation* (hallucination) miss.

The `.github/workflows/evals.yml` runs `pytest` → `run` → `gate` on every PR and uploads the
report artifact; on `main` you snapshot `results.json` into `baselines/main.json`.
