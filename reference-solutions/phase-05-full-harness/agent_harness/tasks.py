"""The dataset — Task dataclass + loader + validator.

A task is either graded by a `end_state_check` (a property scorer name) OR a `judge_rubric`
(fuzzy, judge-agent graded) — at least one is required. `expected` is the substring a
correct final answer must contain, used by the mock end-state scorer.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional

CATEGORIES = ("code-search", "bug-fix", "refactor", "doc-write", "multi-step")


@dataclass
class Task:
    id: str
    category: str
    prompt: str
    timeout_s: int = 300
    end_state_check: Optional[str] = None   # name of a property scorer
    judge_rubric: Optional[str] = None      # for judge-graded tasks
    expected: str = "42"                    # substring a correct answer must contain
    metadata: Dict = field(default_factory=dict)


def load_tasks(path) -> List[Task]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Task(**t) for t in raw]


def validate_task(t: Task) -> List[str]:
    """Return a list of validation errors (empty = valid)."""
    errs: List[str] = []
    if not t.id:
        errs.append("missing id")
    if t.category not in CATEGORIES:
        errs.append(f"unknown category: {t.category}")
    if t.timeout_s < 30:
        errs.append("timeout too short (<30s)")
    if t.end_state_check is None and t.judge_rubric is None:
        errs.append("must have end_state_check or judge_rubric")
    return errs


def save_tasks(tasks: List[Task], path) -> None:
    Path(path).write_text(
        json.dumps([asdict(t) for t in tasks], indent=2), encoding="utf-8"
    )
