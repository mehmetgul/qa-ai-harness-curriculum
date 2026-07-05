"""Layer 2 — the RAG bot under test. MockRAG is deterministic and keyless.

Given a question it returns which chunk ids it *retrieved* and the *answer* it generated —
the two outputs an evaluator needs to separate the two failure modes. The mock bakes in the
exact shapes the harness exists to catch, so attribution is demonstrable offline:

  * q3 ("How tall is Mount Everest?") — retrieval is GOOD (the gold chunk is returned) but
    generation HALLUCINATES ("10 thousand feet over the Alps") -> a generation_failure.
  * q4 ("largest river by discharge") — retrieval FAILS (returns unrelated chunks, not the
    gold one) -> a retrieval_failure, regardless of what the answer says.

Swap MockRAG for a real retriever+LLM and nothing above changes — RagOutput is the contract.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from pydantic import BaseModel, Field

from .triad import content_tokens


class RagOutput(BaseModel):
    question: str
    retrieved_ids: List[str] = Field(default_factory=list)  # ranked, best first
    answer: str = ""


# question -> (ranked retrieved doc ids, generated answer). Deterministic behaviour baked in.
_DEFAULT_TABLE: Dict[str, Tuple[List[str], str]] = {
    "Where is the Eiffel Tower located?":
        (["d1", "d2", "d7"], "The Eiffel Tower is located in Paris, France."),
    "How many chambers does the human heart have?":
        (["d6", "d5", "d3"], "The human heart has four chambers."),
    # GOOD retrieval (d3 is the gold chunk) but the answer is a HALLUCINATION:
    "How tall is Mount Everest?":
        (["d3", "d6", "d8"], "It stands 10 thousand feet over the Alps in Europe."),
    # RETRIEVAL FAILURE: the gold chunk (d4) never gets retrieved:
    "What is the largest river by discharge volume?":
        (["d2", "d7", "d1"], "The Nile River is the longest river in the world."),
    "What is photosynthesis?":
        (["d5", "d6", "d7"],
         "Photosynthesis is the process by which plants convert sunlight into chemical energy."),
}


class MockRAG:
    """Deterministic, keyless RAG bot. Baked answers for the shipped dataset; a lexical
    top-k fallback for any other question so the pipeline never crashes on unseen input."""

    name = "mock"

    def __init__(self, corpus: Dict[str, str], k: int = 3,
                 table: Optional[Dict[str, Tuple[List[str], str]]] = None):
        self.corpus = corpus
        self.k = k
        self.table = _DEFAULT_TABLE if table is None else table

    def run(self, question: str) -> RagOutput:
        if question in self.table:
            retrieved, answer = self.table[question]
            return RagOutput(question=question, retrieved_ids=list(retrieved), answer=answer)
        return self._lexical_fallback(question)

    def _lexical_fallback(self, question: str) -> RagOutput:
        q = set(content_tokens(question))

        def overlap(doc_id: str) -> int:
            return len(q & set(content_tokens(self.corpus[doc_id])))

        ranked = sorted(self.corpus, key=lambda d: (-overlap(d), d))
        retrieved = ranked[: self.k]
        # echo the top chunk as the "answer" — grounded by construction (no hallucination).
        answer = self.corpus[retrieved[0]] if retrieved else ""
        return RagOutput(question=question, retrieved_ids=retrieved, answer=answer)
