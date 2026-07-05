# Add-on reference — RAG Evaluation Harness (finished)

The completed harness for **"Is this RAG bot answering from its sources — and is retrieval or
generation the weak link?"** Both starter TODOs are solved:

1. **`retrieval.py` → `ndcg_at_k`** — `DCG = Σ relᵢ / log2(i+1)` over the top-k, divided by
   the ideal DCG (all relevant docs first). The rank-aware metric that separates a great
   ranking from a lucky one.
2. **`triad.py` → `groundedness`** — fraction of the answer's *content* tokens (stopwords
   removed) supported by the retrieved context. The hallucination localizer.

**Try the starter first.**

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                  # green — lexical triad, deterministic MockRAG
python -m rag_eval run --data data/qa.json
```

## The finding it demonstrates

The mock dataset is rigged so that a plain pass/fail can't tell the two failure modes apart
but this harness can — because groundedness is measured *against the retrieved context*, not
the gold answer:

- **q3 (Everest)** — retrieval is good (`recall@k = 1.0`, `nDCG@k = 1.0`) but the answer
  ("10 thousand feet over the Alps") is unsupported → `groundedness = 0.0` → **generation_failure**.
- **q4 (largest river)** — the gold chunk `d4` is never retrieved (`recall@k = 0`,
  `nDCG@k = 0`) → **retrieval_failure**, no matter what the answer says.
- **q1 / q2 / q5** — retrieved *and* grounded → **ok**.

So the report's breakdown reads **3 ok · 1 retrieval_failure · 1 generation_failure** — it
tells you *which half of the pipeline to fix*, which is the entire point.

Why the stopword set matters: strip it out and q3's answer shares "the / is / of / over"
with the Everest chunk, groundedness floats up toward 1.0, and the hallucination hides. The
`STOPWORDS` set in `triad.py` is what keeps the signal honest.

## What the reference tests add over the starter
- nDCG is 1.0 when the gold doc is rank 1, lower when demoted, 0 when the gold is absent
- groundedness is high for a supported answer, low for the hallucination, and is **not**
  inflated by shared stopwords
- attribution returns `ok` / `generation_failure` / `retrieval_failure` on the right items
- end-to-end: the breakdown is exactly one retrieval + one generation failure, `nDCG > 0`

## The LLM path (optional, keyless by default)
Every triad metric takes an injectable `judge_fn`. Pass `triad.openai_semantic_scorer()`
(it lazy-imports `openai`) to swap lexical overlap for a model — the default `None` keeps the
whole harness offline so CI stays keyless.
