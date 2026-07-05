"""A suite = a named set of cases + a pass-rate threshold to be 'green'."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class EvalCase(BaseModel):
    id: str
    input: str
    target: Optional[str] = None
    context: Optional[str] = None          # for RAG cases
    keywords: List[str] = Field(default_factory=list)


class Suite(BaseModel):
    name: str
    threshold: float = 0.7                  # minimum pass-rate for the suite to pass CI
    cases: List[EvalCase]
