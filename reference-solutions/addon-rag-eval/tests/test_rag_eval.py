"""Reference tests — the DONE modules plus the two solved TODOs (nDCG@k, groundedness) and
the end-to-end finding: groundedness localizes the hallucination and attribution names the
right stage on every failure.
"""
from pathlib import Path

from rag_eval.attribute import attribute_failure
from rag_eval.dataset import load_corpus, load_dataset, validate_item
from rag_eval.pipeline import MockRAG
from rag_eval.report import build_report, evaluate, to_markdown
from rag_eval.retrieval import mrr, ndcg_at_k, precision_at_k, recall_at_k
from rag_eval.triad import answer_relevance, content_tokens, context_relevance, groundedness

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


# --- solved TODO #1: nDCG@k ----------------------------------------------------------

def test_ndcg_is_one_when_gold_is_ranked_first():
    assert ndcg_at_k(["d3", "d6", "d8"], ["d3"], k=3) == 1.0


def test_ndcg_penalizes_a_later_rank():
    # same relevant doc, demoted to rank 2 -> DCG = 1/log2(3), IDCG = 1 -> ~0.63 < 1.
    val = ndcg_at_k(["d6", "d3", "d8"], ["d3"], k=3)
    assert 0.0 < val < 1.0
    assert ndcg_at_k(["d6", "d3", "d8"], ["d3"], k=3) < ndcg_at_k(["d3", "d6"], ["d3"], k=3)


def test_ndcg_zero_when_gold_missing():
    assert ndcg_at_k(["d2", "d7", "d1"], ["d4"], k=3) == 0.0


# --- solved TODO #2: groundedness ----------------------------------------------------

def test_groundedness_high_for_a_supported_answer():
    corpus = load_corpus(CORPUS)
    g = groundedness("The Eiffel Tower is located in Paris, France.", [corpus["d1"]])
    assert g >= 0.8


def test_groundedness_localizes_the_hallucination():
    # q3: retrieval is GOOD (gold d3 is present), but the answer is made up. Groundedness
    # against the retrieved context must be LOW — that is what pins the blame on generation.
    corpus = load_corpus(CORPUS)
    out = MockRAG(corpus).run("How tall is Mount Everest?")
    chunks = [corpus[d] for d in out.retrieved_ids]
    assert "d3" in out.retrieved_ids                      # retrieval was fine
    assert groundedness(out.answer, chunks) < 0.5         # generation was not


def test_stopwords_do_not_inflate_groundedness():
    # The answer shares every function word with the context (it/is/on/the) but its one
    # CONTENT token ("moon") is unsupported. Stopwords stripped -> groundedness is 0, not 1.
    corpus = load_corpus(CORPUS)
    assert groundedness("It is on the Moon.", [corpus["d1"]]) == 0.0


# --- attribution names the right stage ----------------------------------------------

def _row_by_id(rows, iid):
    return next(r for r in rows if r["id"] == iid)


def test_attribution_ok_generation_and_retrieval():
    corpus = load_corpus(CORPUS)
    rows = evaluate(load_dataset(QA), corpus, MockRAG(corpus))
    assert _row_by_id(rows, "q1")["attribution"] == "ok"                    # grounded + retrieved
    assert _row_by_id(rows, "q3")["attribution"] == "generation_failure"    # retrieved, hallucinated
    assert _row_by_id(rows, "q4")["attribution"] == "retrieval_failure"     # gold never retrieved


def test_report_breakdown_has_one_of_each_failure():
    corpus = load_corpus(CORPUS)
    rows = evaluate(load_dataset(QA), corpus, MockRAG(corpus))
    report = build_report(rows)
    assert report["breakdown"]["retrieval_failure"] == 1
    assert report["breakdown"]["generation_failure"] == 1
    assert report["breakdown"]["ok"] == 3
    # nDCG is live now: it must not be uniformly zero across the set.
    assert report["means"]["ndcg@k"] > 0.0
