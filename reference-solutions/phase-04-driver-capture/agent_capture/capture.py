"""Capture: build a Trace incrementally as an agent runs.

The `TraceBuilder.span(...)` context manager times a block and records a Span. The clock
is injectable so tests (and the MockDriver) get deterministic timings — real drivers use
the wall clock.
"""
from __future__ import annotations

import time
from typing import Callable, Optional

from .trace import Span, SpanKind, Trace


def wall_clock_ms() -> float:
    return time.perf_counter() * 1000


class StepClock:
    """Deterministic clock: each call advances by `step` ms. Great for tests/mocks."""

    def __init__(self, step: float = 100.0, start: float = 0.0):
        self.step = step
        self.now = start

    def __call__(self) -> float:
        v = self.now
        self.now += self.step
        return v


class TraceBuilder:
    def __init__(self, trace_id: str, task: str = "", clock: Optional[Callable[[], float]] = None):
        self.clock = clock or wall_clock_ms
        self.trace = Trace(trace_id=trace_id, task=task)
        self._n = 0

    def span(self, name: str, kind: SpanKind = SpanKind.agent, **attributes) -> "_SpanCtx":
        return _SpanCtx(self, name, kind, attributes)

    def finish(self, final_output: str = "", success: Optional[bool] = None) -> Trace:
        self.trace.final_output = final_output
        self.trace.success = success
        return self.trace


class _SpanCtx:
    def __init__(self, builder: TraceBuilder, name: str, kind: SpanKind, attributes: dict):
        self.b = builder
        self.name = name
        self.kind = kind
        self.attributes = dict(attributes)

    def set(self, **attrs) -> "_SpanCtx":
        self.attributes.update(attrs)
        return self

    def __enter__(self) -> "_SpanCtx":
        self.start = self.b.clock()
        return self

    def __exit__(self, *exc) -> None:
        end = self.b.clock()
        self.b._n += 1
        self.b.trace.spans.append(
            Span(
                id=f"s{self.b._n}",
                name=self.name,
                kind=self.kind,
                start_ms=self.start,
                end_ms=end,
                attributes=self.attributes,
            )
        )
