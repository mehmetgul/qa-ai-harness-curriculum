"""The dataset — a Task dataclass + loader + a matcher the CLI uses.

Each task carries the `policy_id` that scripts the MockLLM, plus the judge's expectations:
`expected` (the substring a correct answer must contain), `ideal_steps`, and `ideal_tool`
(what an efficient trajectory looks like).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class Task:
    id: str
    question: str
    expected: str
    policy_id: str
    ideal_steps: int = 1
    ideal_tool: str = ""


def load_tasks(path) -> List[Task]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Task(**t) for t in raw]


def _norm(text: str) -> str:
    """Lowercase and strip non-alphanumerics — for lenient CLI text matching."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def find_task(tasks: List[Task], text: str) -> Optional[Task]:
    """Match free-text CLI input to a sample task (exact-ish, then substring either way)."""
    norm = _norm(text)
    for t in tasks:
        if _norm(t.question) == norm:
            return t
    for t in tasks:
        q = _norm(t.question)
        if q and (q in norm or norm in q):
            return t
    return None
