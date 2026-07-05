# Phase 2 reference — Manual Eval Craft (finished)

The completed version: an **LLM-as-judge** with a **position-swap control** for pairwise
comparison, and **McNemar's exact test** for paired significance. **Try the starter first.**

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                 # green, no keys (judge is injectable)
python -m eval_craft score --dataset data/tasks.jsonl

# Real judge:
pip install openai   # + set OPENAI_API_KEY, then call llm_judge() with judge_fn=None
```

## What's implemented over the starter
- `scorers.llm_judge` — grades an answer PASS/FAIL with a rationale. `judge_fn` is injectable,
  so tests pass a fake and real runs lazy-import OpenAI.
- `scorers.pairwise_judge` — A-vs-B with the **swap control**: a winner only counts if it wins
  in *both* orderings, which cancels position bias (a judge that always favours the first slot
  yields a tie, as the test proves).
- `stats.mcnemar_exact` — two-sided exact-binomial p-value on the discordant pairs. Small-sample
  correct; the honest way to answer "is this +Δ real?".

> These are the two ideas Phase 2 hammers: a judge is only as good as its calibration and bias
> controls, and a paired comparison needs a paired test.
