"""The data model for an eval: tasks in, grades out."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class EvalTask(BaseModel):
    """One labelled item in your eval dataset."""

    id: str
    category: str = "general"
    prompt: str
    reference: Optional[str] = None            # gold answer, if there is one exact answer
    keywords: List[str] = Field(default_factory=list)   # must-contain terms (partial credit)
    difficulty: str = "medium"                 # easy | medium | hard
    tags: List[str] = Field(default_factory=list)


class Grade(BaseModel):
    """The verdict a scorer gives one answer to one task."""

    task_id: str
    arm: str = "model"
    passed: bool = False
    score: float = 0.0
    rationale: str = ""
