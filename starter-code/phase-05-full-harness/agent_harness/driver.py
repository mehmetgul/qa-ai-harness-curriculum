"""Layer 1 — Driver. Produces a Trace for one (task, arm, model, seed).

MockDriver is deterministic and keyless so the whole harness runs + tests pass offline.
It bakes in the hypothesis we want the harness to *measure*, not assume: the treatment arm
is cheaper (fewer/shorter turns) while correctness is decided by (task, seed) alone — the
same on every arm. A good harness would then show "big cost win, no correctness change".

Swap this for the Phase 4 SubprocessDriver/CopilotCLIDriver and nothing above changes —
that's the point of Trace-as-contract.
"""
from __future__ import annotations

from typing import Optional

from .arms import Arm
from .capture import StepClock, TraceBuilder
from .trace import SpanKind, Trace

CORRECT_ANSWER = "the answer is 42"


class AgentDriver:
    name = "base"

    def run(self, task_id: str, prompt: str, arm: Arm, model: str, seed: int) -> Trace:  # pragma: no cover
        raise NotImplementedError


def _is_correct(task_id: str, seed: int) -> bool:
    """Deterministic ~80% correctness that depends on (task, seed) but NOT on the arm."""
    return (abs(hash((task_id, seed))) % 10) < 8


class MockDriver(AgentDriver):
    name = "mock"

    def __init__(self, model: str = "gpt-4o-mini"):
        self.model = model

    def run(self, task_id: str, prompt: str, arm: Arm, model: Optional[str] = None,
            seed: int = 0) -> Trace:
        model = model or self.model
        # tiny deterministic per-(arm,seed) jitter so aggregates aren't perfectly flat
        jitter = (abs(hash((task_id, arm.name, seed))) % 5) - 2  # -2..+2
        turns = max(1, arm.turns + (1 if jitter > 1 else 0))
        out_per_turn = max(1, arm.tokens_per_turn + jitter)
        prompt_tokens = max(1, len(prompt) // 4) + arm.prompt_tokens

        b = TraceBuilder(
            trace_id=f"{arm.name}-{task_id}-s{seed}",
            task=prompt, clock=StepClock(step=90),
        )
        for i in range(turns):
            # first turn carries the prompt tokens; every turn emits output tokens
            with b.span(f"turn-{i}", SpanKind.llm, model=model,
                        tokens_in=(prompt_tokens if i == 0 else 8),
                        tokens_out=out_per_turn):
                pass
            if i == 0:
                with b.span("search", SpanKind.tool, args={"q": prompt[:40]}):
                    pass

        correct = _is_correct(task_id, seed)
        answer = CORRECT_ANSWER if correct else "i could not determine the value"
        t = b.finish(final_output=answer, success=correct)
        t.arm, t.model, t.seed = arm.name, model, seed
        return t
