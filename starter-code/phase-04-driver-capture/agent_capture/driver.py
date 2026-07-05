"""Drivers — the 'WebDriver' of agent testing: drive an agent on a task, return a Trace.

`MockDriver` is a deterministic fake agent so the whole capture pipeline runs and tests pass
with no real agent, API, or keys. Your lab: implement `SubprocessDriver` to drive a real CLI
agent (Copilot CLI, your own, ...) and parse its run into a Trace.
"""
from __future__ import annotations

from typing import List, Optional

from .capture import StepClock, TraceBuilder
from .trace import SpanKind, Trace


class AgentDriver:
    name = "base"

    def run(self, task: str) -> Trace:  # pragma: no cover - interface
        raise NotImplementedError


class MockDriver(AgentDriver):
    """A canned agent: think -> call a tool -> answer. Deterministic (StepClock)."""

    name = "mock"

    def __init__(self, tool: str = "search", answer: str = "the answer is 42"):
        self.tool = tool
        self.answer = answer

    def run(self, task: str) -> Trace:
        b = TraceBuilder(trace_id=f"mock-{abs(hash(task)) % 10000}", task=task, clock=StepClock(step=100))
        with b.span("plan", SpanKind.llm, model="mock-1", tokens=40):
            pass
        with b.span(self.tool, SpanKind.tool, args={"q": task[:40]}):
            pass
        with b.span("answer", SpanKind.llm, model="mock-1", tokens=60):
            pass
        return b.finish(final_output=self.answer, success=True)


class SubprocessDriver(AgentDriver):
    """Drive a real CLI agent as a subprocess and parse its output into a Trace."""

    name = "subprocess"

    def __init__(self, command: List[str], timeout: Optional[float] = 120):
        self.command = command
        self.timeout = timeout

    def run(self, task: str) -> Trace:
        # TODO(LAB): run the agent CLI on `task`, capture stdout/stderr + latency, and wrap
        #   the run in a Trace (at minimum: one agent span with the timing, final_output=stdout,
        #   success based on exit code). See reference-solutions for a working version.
        raise NotImplementedError("implement SubprocessDriver.run (Phase 4)")
