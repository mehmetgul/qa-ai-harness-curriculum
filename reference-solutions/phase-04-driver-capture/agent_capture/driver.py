"""Drivers — reference solution. SubprocessDriver drives any CLI agent as a subprocess."""
from __future__ import annotations

import subprocess
import time
from typing import List, Optional

from .capture import StepClock, TraceBuilder, wall_clock_ms
from .trace import SpanKind, Trace


class AgentDriver:
    name = "base"

    def run(self, task: str) -> Trace:  # pragma: no cover - interface
        raise NotImplementedError


class MockDriver(AgentDriver):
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
    """Drive a real CLI agent: run `[*command, task]`, capture stdout + latency into a Trace.

    The command placeholder token '{task}' (if present) is replaced with the task; otherwise
    the task is appended as the final argument.
    """

    name = "subprocess"

    def __init__(self, command: List[str], timeout: Optional[float] = 120):
        self.command = command
        self.timeout = timeout

    def _argv(self, task: str) -> List[str]:
        if any("{task}" in c for c in self.command):
            return [c.replace("{task}", task) for c in self.command]
        return [*self.command, task]

    def run(self, task: str) -> Trace:
        b = TraceBuilder(trace_id=f"proc-{abs(hash(task)) % 10000}", task=task, clock=wall_clock_ms)
        argv = self._argv(task)
        with b.span("agent", SpanKind.agent, command=" ".join(argv)) as span:
            t0 = time.perf_counter()
            try:
                proc = subprocess.run(
                    argv, capture_output=True, text=True, timeout=self.timeout
                )
                out, code = proc.stdout.strip(), proc.returncode
                err = proc.stderr.strip()
            except Exception as exc:
                out, code, err = "", -1, f"{type(exc).__name__}: {exc}"
            span.set(exit_code=code, wall_ms=(time.perf_counter() - t0) * 1000, stderr=err[:500])
        return b.finish(final_output=out, success=(code == 0))
