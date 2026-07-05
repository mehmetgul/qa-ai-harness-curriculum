"""The Trace — THE contract of the whole harness (vendored from Phase 4).

A driver produces a Trace; every layer above (scorers, reporting) only reads a Trace.
That decoupling is why you can replay a saved run through new scorers without ever
launching an agent again. Keep this schema stable and everything else composes.

Phase 5 adds token accounting: each llm span carries `tokens_in` / `tokens_out`,
so the trajectory scorer can compute $ cost straight off the trace.
"""
from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class SpanKind(str, Enum):
    agent = "agent"
    llm = "llm"
    tool = "tool"


class Span(BaseModel):
    id: str
    name: str
    kind: SpanKind = SpanKind.agent
    start_ms: float = 0.0
    end_ms: float = 0.0
    parent_id: Optional[str] = None
    attributes: Dict[str, Any] = Field(default_factory=dict)  # model, tokens_in/out, tool args...

    @property
    def duration_ms(self) -> float:
        return self.end_ms - self.start_ms


class Trace(BaseModel):
    trace_id: str
    task: str = ""
    arm: str = ""            # which arm produced this run (baseline|control|treatment)
    model: str = ""          # the model under test
    seed: int = 0            # replicate id
    spans: List[Span] = Field(default_factory=list)
    final_output: str = ""
    success: Optional[bool] = None

    # --- derived views a scorer cares about ---
    def by_kind(self, kind: SpanKind) -> List[Span]:
        return [s for s in self.spans if s.kind == kind]

    def tool_calls(self) -> List[Span]:
        return self.by_kind(SpanKind.tool)

    def llm_calls(self) -> List[Span]:
        return self.by_kind(SpanKind.llm)

    def turn_count(self) -> int:
        return len(self.llm_calls())

    def tokens_in(self) -> int:
        return sum(int(s.attributes.get("tokens_in", 0)) for s in self.spans)

    def tokens_out(self) -> int:
        return sum(int(s.attributes.get("tokens_out", 0)) for s in self.spans)

    def total_ms(self) -> float:
        return sum(s.duration_ms for s in self.spans)

    def used_tool(self, name: str) -> bool:
        return any(s.name == name for s in self.tool_calls())

    def save(self, path) -> None:
        Path(path).write_text(self.model_dump_json(indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path) -> "Trace":
        return cls.model_validate_json(Path(path).read_text(encoding="utf-8"))
