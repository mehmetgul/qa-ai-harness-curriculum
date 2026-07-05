# Phase 2 starter — Manual Eval Craft

A tiny eval framework: a JSONL dataset, scorers, and the **paired statistics** that tell you
whether a pass-rate difference is real. The plumbing is done; your lab implements the two
pieces that matter most in Phase 2.

> Copy into **your** repo. Grow `data/tasks.jsonl` into your ≥30-task labelled dataset.

## Run it (no API keys)

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                 # passes on a clean clone
python -m eval_craft score --dataset data/tasks.jsonl  # per-category pass-rate + 95% CI
```

## Your lab (the `TODO`s)

1. `scorers.llm_judge` — an LLM-as-judge; calibrate it (agreement with your hand-labels)
   and use a **position-swap** control for pairwise A-vs-B judging.
2. `stats.mcnemar_exact` — the paired significance test for two arms on the same tasks.

Keep the existing tests green and add tests for both. Finished version in
`reference-solutions/phase-02-eval-craft/` — **try first, peek after.**

## Files

```
eval_craft/
├── schema.py    # EvalTask, Grade
├── dataset.py   # load/save/validate JSONL (done)
├── scorers.py   # exact_match, keyword_match (done); llm_judge (TODO)  ← lab
├── stats.py     # pass_rate, wilson_ci, discordant_pairs (done); mcnemar_exact (TODO)  ← lab
├── compare.py   # score a dataset, bucket by category (done)
└── cli.py
data/tasks.jsonl # sample dataset — replace with your own
tests/test_eval.py
```
