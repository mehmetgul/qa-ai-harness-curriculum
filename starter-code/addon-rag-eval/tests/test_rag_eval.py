"""Starter tests — cover the modules that are already DONE.

The two TODOs (retrieval.nDCG@k, triad.groundedness) are exercised by the reference-solution
tests, not here. These prove the wiring is sound: the dataset loads, the DONE retrieval
metrics and the two DONE triad metrics are correct, the mock bot is deterministic, and the
report renders end to end.
"""
from pathlib import Path

from rag_eval.attribute import attribute_failure
from rag_eval.dataset import load_corpus, load_dataset, validate_item
from rag_eval.pipeline import MockRAG
from rag_eval.report import build_report, evaluate, to_markdown
from rag_eval.retrieval import mrr, precision_at_k, recall_at_k
from rag_eval.triad import answer_relevance, content_tokens, context_relevance

DATA = Path(__file__).resolve().parent.parent / "data"
QA = DATA / "qa.json"
CORPUS = DATA / "corpus.json"


def test_dataset_loads_and_validates():
    corpus = load_corpus(CORPUS)
    items = load_dataset(QA)
    assert len(items) == 5
    assert all(validate_item(it, corpus) == [] for it in items)


def test_validate_catches_dangling_gold_id():
    corpus = load_corpus(CORPUS)
    items = load_dataset(QA)
    bad = items[0].model_copy(update={"gold_doc_ids": ["does-not-exist"]})
    assert any("not in corpus" in e for e in validate_item(bad, corpus))


def test_precision_and_recall_at_k():
    retrieved = ["d1", "d2", "d7"]
    assert precision_at_k(retrieved, ["d1"], k=3) == 1 / 3
    assert recall_at_k(retrieved, ["d1"], k=3) == 1.0
    # gold missed entirely
    assert recall_at_k(["d2", "d7", "d1"], ["d4"], k=3) == 0.0
    assert precision_at_k(["d2", "d7", "d1"], ["d4"], k=3) == 0.0


def test_mrr_rewards_earlier_hits():
    assert mrr(["d3", "d6", "d8"], ["d3"]) == 1.0          # rank 1
    assert mrr(["d6", "d3", "d8"], ["d3"]) == 0.5          # rank 2
    assert mrr(["d2", "d7", "d1"], ["d4"]) == 0.0          # never


def test_content_tokens_drop_stopwords():
    toks = content_tokens("Where is the Eiffel Tower located?")
    assert "the" not in toks and "is" not in toks
    assert "eiffel" in toks and "tower" in toks


def test_context_relevance_high_when_chunks_match_question():
    corpus = load_corpus(CORPUS)
    rel = context_relevance("How tall is Mount Everest?", [corpus["d3"]])
    assert rel > 0.5


def test_answer_relevance_high_when_answer_addresses_question():
    ar = answer_relevance("The Eiffel Tower is located in Paris, France.",
                          "Where is the Eiffel Tower located?")
    assert ar == 1.0


def test_mockrag_is_deterministic_and_bakes_the_two_failure_modes():
    corpus = load_corpus(CORPUS)
    rag = MockRAG(corpus)
    a = rag.run("How tall is Mount Everest?")
    b = rag.run("How tall is Mount Everest?")
    assert a.retrieved_ids == b.retrieved_ids and a.answer == b.answer
    # q3: retrieval GOOD (gold d3 present) but answer hallucinated
    assert "d3" in a.retrieved_ids
    # q4: retrieval FAILS (gold d4 absent)
    assert "d4" not in rag.run("What is the largest river by discharge volume?").retrieved_ids


def test_attribution_flags_retrieval_failure():
    # recall below threshold -> retrieval_failure, independent of groundedness.
    assert attribute_failure(retrieval_score=0.0, groundedness=1.0) == "retrieval_failure"


def test_report_renders_without_crashing():
    corpus = load_corpus(CORPUS)
    items = load_dataset(QA)
    rows = evaluate(items, corpus, MockRAG(corpus))
    md = to_markdown(rows, build_report(rows))
    assert "# RAG evaluation report" in md
    assert len(rows) == 5
