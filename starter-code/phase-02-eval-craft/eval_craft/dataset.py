"""Load / save / validate an eval dataset stored as JSONL (one task per line)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import List

from .schema import EvalTask


def load_tasks(path) -> List[EvalTask]:
    tasks: List[EvalTask] = []
    for i, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            tasks.append(EvalTask(**json.loads(line)))
        except Exception as exc:  # bad JSON or schema violation — say which line
            raise ValueError(f"{path}:{i}: {exc}") from exc
    validate_unique_ids(tasks)
    return tasks


def save_tasks(tasks: List[EvalTask], path) -> None:
    body = "\n".join(t.model_dump_json() for t in tasks)
    Path(path).write_text(body + "\n", encoding="utf-8")


def validate_unique_ids(tasks: List[EvalTask]) -> None:
    seen = set()
    for t in tasks:
        if t.id in seen:
            raise ValueError(f"duplicate task id: {t.id}")
        seen.add(t.id)
