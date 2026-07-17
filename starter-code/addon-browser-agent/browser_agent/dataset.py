"""Load web tasks from data/tasks.json into Task objects."""
from __future__ import annotations

import json
from pathlib import Path
from typing import List

from .models import Page, Task

DATA = Path(__file__).resolve().parent.parent / "data" / "tasks.json"


def load_tasks(path: Path = DATA) -> List[Task]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    tasks = []
    for t in raw:
        page = Page(
            url=t["page"]["url"],
            selectors=frozenset(t["page"]["selectors"]),
            goal_selector=t["page"]["goal_selector"],
        )
        tasks.append(Task(
            id=t["id"], prompt=t["prompt"], page=page,
            optimal_actions=t["optimal_actions"], category=t.get("category", "web"),
        ))
    return tasks
