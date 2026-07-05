"""Layer 1 — the run history store: an append-only JSONL of every eval run.

Each line is one RunRecord: a run `id` (you PASS IT IN — no datetime.now at import, so a
test's history is reproducible), the commit/label that produced it, its pass_rate, mean_cost,
and the per-case `scores` the drift monitor compares. Append-only: CI never rewrites history,
it only adds the newest run — which is what makes the baseline "rolling".
"""
from __future__ import annotations

from pathlib import Path
from typing import List

from pydantic import BaseModel, Field


class RunRecord(BaseModel):
    id: str                       # caller-supplied id (e.g. a UTC stamp or a build number)
    label: str = ""               # commit sha / branch / PR label
    pass_rate: float = 0.0        # fraction of eval cases that passed, in [0, 1]
    mean_cost: float = 0.0        # mean $ per case for this run
    scores: List[float] = Field(default_factory=list)  # per-case scores (for drift)
    passed: bool = True           # was this run GREEN (accepted into the rolling baseline)?


def load_history(path) -> List[RunRecord]:
    """Read the append-only JSONL. Missing file -> empty history (cold start, never crash)."""
    p = Path(path)
    if not p.exists():
        return []
    out: List[RunRecord] = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            out.append(RunRecord.model_validate_json(line))
    return out


def append_run(path, record: RunRecord) -> None:
    """Append one run as a JSONL line (creating the file/dir if needed). Never rewrites."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(record.model_dump_json() + "\n")


def load_run(path) -> RunRecord:
    """Load a single run from a JSON file — the 'incoming' run under test."""
    return RunRecord.model_validate_json(Path(path).read_text(encoding="utf-8"))
