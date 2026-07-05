"""rag_eval — a RAG Evaluation Harness (add-on, REFERENCE).

Question it answers: *"Is this RAG bot answering from its sources — and is retrieval or
generation the weak link?"* It scores a retrieval+generation pipeline and attributes each
failure to the stage that actually caused it.

Modules (bottom -> top):
  1. dataset      — load Q/A items (question, gold_doc_ids, gold answer) + the doc corpus
  2. pipeline     — MockRAG: deterministic, keyless bot under test (retrieved ids + answer)
  3. retrieval    — retrieval metrics: precision@k, recall@k, MRR, nDCG@k
  4. triad        — the RAG triad (lexical, keyless): context_relevance, groundedness,
                    answer_relevance — with an injectable judge_fn hook for a future LLM path
  5. attribute    — classify each failure: retrieval_failure | generation_failure | ok
  6. report       — per-item triad + retrieval metrics + a failure-attribution breakdown

Both starter TODOs are solved here: `retrieval.ndcg_at_k` (rank-aware retrieval quality) and
`triad.groundedness` (the hallucination localizer). Run `pytest` — all green.
"""
from .dataset import QAItem, load_corpus, load_dataset, validate_item
from .pipeline import MockRAG, RagOutput
from .retrieval import mrr, ndcg_at_k, precision_at_k, recall_at_k
from .triad import answer_relevance, context_relevance, groundedness
from .attribute import attribute_failure

__all__ = [
    "QAItem", "load_corpus", "load_dataset", "validate_item",
    "MockRAG", "RagOutput",
    "precision_at_k", "recall_at_k", "mrr", "ndcg_at_k",
    "context_relevance", "groundedness", "answer_relevance",
    "attribute_failure",
]
