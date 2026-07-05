"""Layer 6 — Reporting. Score every item, then render a decision-ready markdown report.

`evaluate` is the join: for each QA item it runs the bot, computes the four retrieval metrics
against the gold doc ids, computes the RAG triad against the retrieved chunk text, and asks
`attribute_failure` which stage to blame. `build_report` rolls those up; `to_markdown` prints
a per-item table plus the failure-attribution breakdown a reader actually decides on.
"""
from __future__ import annotations

from collections import Counter
from statistics import mean
from typing import Dict, List

from .attribute import attribute_failure
from .dataset import QAItem
from .pipeline import MockRAG
from .retrieval import mrr, ndcg_at_k, precision_at_k, recall_at_k
from .triad import answer_relevance, context_relevance, groundedness


def evaluate(items: List[QAItem], corpus: Dict[str, str], rag: MockRAG,
             k: int = 3) -> List[Dict]:
    """Score every item -> one flat row each (retrieval metrics + triad + attribution)."""
    rows: List[Dict] = []
    for item in items:
        out = rag.run(item.question)
        chunks = [corpus.get(d, "") for d in out.retrieved_ids]

        retrieval = {
            "precision@k": precision_at_k(out.retrieved_ids, item.gold_doc_ids, k),
            "recall@k": recall_at_k(out.retrieved_ids, item.gold_doc_ids, k),
            "mrr": mrr(out.retrieved_ids, item.gold_doc_ids),
            "ndcg@k": ndcg_at_k(out.retrieved_ids, item.gold_doc_ids, k),
        }
        triad = {
            "context_relevance": context_relevance(item.question, chunks),
            "groundedness": groundedness(out.answer, chunks),
            "answer_relevance": answer_relevance(out.answer, item.question),
        }
        label = attribute_failure(retrieval["recall@k"], triad["groundedness"])
        rows.append({
            "id": item.id,
            "question": item.question,
            "retrieved_ids": out.retrieved_ids,
            "gold_doc_ids": item.gold_doc_ids,
            "answer": out.answer,
            "retrieval": retrieval,
            "triad": triad,
            "attribution": label,
        })
    return rows


def build_report(rows: List[Dict]) -> Dict:
    """Roll rows up into an attribution breakdown + mean metrics."""
    n = len(rows)
    breakdown = Counter(r["attribution"] for r in rows)
    if n == 0:
        return {"n": 0, "breakdown": {}, "means": {}}

    def avg(section: str, key: str) -> float:
        return mean(r[section][key] for r in rows)

    means = {
        "precision@k": avg("retrieval", "precision@k"),
        "recall@k": avg("retrieval", "recall@k"),
        "mrr": avg("retrieval", "mrr"),
        "ndcg@k": avg("retrieval", "ndcg@k"),
        "context_relevance": avg("triad", "context_relevance"),
        "groundedness": avg("triad", "groundedness"),
        "answer_relevance": avg("triad", "answer_relevance"),
    }
    return {"n": n, "breakdown": dict(breakdown), "means": means}


def to_markdown(rows: List[Dict], report: Dict) -> str:
    lines = ["# RAG evaluation report", ""]
    lines.append(f"Scored **{report['n']}** items. Failure attribution:")
    lines.append("")
    for label in ("ok", "retrieval_failure", "generation_failure"):
        count = report["breakdown"].get(label, 0)
        lines.append(f"- **{label}**: {count}")
    lines.append("")

    lines.append("| id | attribution | recall@k | ndcg@k | ctx_rel | grounded | ans_rel |")
    lines.append("|---|---|---|---|---|---|---|")
    for r in rows:
        rt, tr = r["retrieval"], r["triad"]
        lines.append(
            f"| {r['id']} | {r['attribution']} | {rt['recall@k']:.2f} | {rt['ndcg@k']:.2f} "
            f"| {tr['context_relevance']:.2f} | {tr['groundedness']:.2f} "
            f"| {tr['answer_relevance']:.2f} |"
        )

    failures = [r for r in rows if r["attribution"] != "ok"]
    if failures:
        lines += ["", "## Failures — which stage to fix", ""]
        for r in failures:
            if r["attribution"] == "retrieval_failure":
                why = (f"gold {r['gold_doc_ids']} not retrieved (got {r['retrieved_ids']}); "
                       f"fix RETRIEVAL")
            else:
                why = (f"retrieval ok but answer unsupported "
                       f"(groundedness {r['triad']['groundedness']:.2f}); fix GENERATION")
            lines.append(f"- **{r['id']}** — {why}")

    m = report.get("means", {})
    if m:
        lines += ["", "## Mean metrics", "",
                  f"- retrieval: precision@k {m['precision@k']:.2f} · recall@k "
                  f"{m['recall@k']:.2f} · MRR {m['mrr']:.2f} · nDCG@k {m['ndcg@k']:.2f}",
                  f"- triad: context_relevance {m['context_relevance']:.2f} · groundedness "
                  f"{m['groundedness']:.2f} · answer_relevance {m['answer_relevance']:.2f}"]
    return "\n".join(lines) + "\n"
