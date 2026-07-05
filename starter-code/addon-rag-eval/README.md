# Add-on starter — RAG Evaluation Harness

A harness that answers the question every RAG demo dodges: **"Is this bot answering from its
sources — and when it's wrong, is retrieval or generation the weak link?"**

It scores a retrieval+generation pipeline and, crucially, **attributes each failure to the
stage that caused it** — so "the bot is wrong" becomes "fix retrieval on q4, fix the prompt
on q3."

Everything is **keyless and deterministic**: the triad is lexical (token overlap) and the
`MockRAG` bot is baked to reproduce the two failure modes offline, so `pytest` is green with
only `pydantic` + `pytest`.

## The two things it measures

```
retrieval metrics  ── did the RIGHT context arrive?   (precision@k, recall@k, MRR, nDCG@k)
RAG triad          ── context_relevance · groundedness · answer_relevance
                        │
attribution        ── retrieval_failure | generation_failure | ok
```

The mock dataset is rigged so attribution is demonstrable:
- **q3 (Everest)** — retrieval is *good* (gold chunk returned) but the answer hallucinates
  ("10 thousand feet over the Alps") → **generation_failure**.
- **q4 (largest river)** — retrieval *fails* (gold chunk never retrieved) → **retrieval_failure**.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                  # green once you finish the TODOs
python -m rag_eval run --data data/qa.json
```

## Your job — 2 TODOs

The done modules already pass tests. Two gaps make the report meaningful:

1. **`retrieval.py` → `ndcg_at_k`** — the only rank-aware retrieval metric. `DCG = Σ relᵢ /
   log2(i+1)` over the top-k (1-based rank); divide by the *ideal* DCG (all relevant docs
   first). Until you do, `ndcg@k` reads `0.00` for every item and you can't tell a great
   ranking from a lucky one. (precision/recall/MRR are already DONE.)
2. **`triad.py` → `groundedness`** — the fraction of the *answer* supported by the *retrieved
   context*, **stopwords removed**. This is the metric that localizes hallucination: with it,
   q3's made-up answer scores low and gets tagged `generation_failure`. Leave stopwords in
   and every answer looks grounded — that footgun is exactly why the STOPWORD set exists.

The finished versions live in `reference-solutions/addon-rag-eval/` — **try first, peek after.**

## Module map

| Module | Job |
|---|---|
| `dataset.py` | load QA items (question, gold_doc_ids, gold answer) + the doc corpus |
| `pipeline.py` | `MockRAG` — deterministic bot under test → retrieved ids + answer |
| `retrieval.py` | precision@k · recall@k · MRR · **nDCG@k (TODO 1)** |
| `triad.py` | context_relevance · **groundedness (TODO 2)** · answer_relevance (+ LLM hook) |
| `attribute.py` | retrieval-first decision tree → the failing stage |
| `report.py` | per-item table + failure-attribution breakdown |
| `cli.py` | `rag-eval run` (utf-8 stdout) |
