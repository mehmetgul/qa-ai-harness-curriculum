"""The dataset — QA items + the document corpus, loaded from JSON.

A QA item is one evaluation case: a `question`, the `gold_doc_ids` that are actually relevant
to it (the retrieval ground truth), and a gold `answer`. The corpus is a flat {doc_id: text}
map — the pool the RAG bot retrieves from. Keep the schema stable and every layer composes.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from pydantic import BaseModel, Field


class QAItem(BaseModel):
    id: str
    question: str
    gold_doc_ids: List[str] = Field(default_factory=list)  # doc ids that ARE relevant
    answer: str = ""                                        # the gold answer
    metadata: Dict[str, Any] = Field(default_factory=dict)


def load_dataset(path) -> List[QAItem]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [QAItem.model_validate(item) for item in raw]


def load_corpus(path) -> Dict[str, str]:
    """Load the {doc_id: text} corpus the bot retrieves from."""
    return dict(json.loads(Path(path).read_text(encoding="utf-8")))


def validate_item(item: QAItem, corpus: Dict[str, str]) -> List[str]:
    """Return a list of validation errors (empty = valid)."""
    errs: List[str] = []
    if not item.id:
        errs.append("missing id")
    if not item.question.strip():
        errs.append("empty question")
    if not item.gold_doc_ids:
        errs.append("no gold_doc_ids (retrieval has no ground truth)")
    for d in item.gold_doc_ids:
        if d not in corpus:
            errs.append(f"gold doc id not in corpus: {d}")
    return errs
