"""agent_harness — the full 6-layer test harness (Phase 5 capstone, STARTER).

Layers (bottom→top):
  1. driver      — drives the agent under test (here: a mock, arm-aware)
  2. trace        — THE contract every layer above speaks (vendored from Phase 4)
  3. arms         — baseline / control / treatment (isolate ONE variable)
  4. scorers      — trajectory (cost/turns/refusal) + end_state + judge
  5. orchestration — run the task×arm×seed grid with a budget + retries
  6. report       — turn results.jsonl into a decision-ready markdown report

Fill the TODOs (see README). Run `pytest` — the done layers are already green.
"""
from .trace import Span, SpanKind, Trace
from .arms import ARMS, Arm
from .driver import AgentDriver, MockDriver
from .tasks import Task, load_tasks, validate_task

__all__ = [
    "Span", "SpanKind", "Trace",
    "ARMS", "Arm",
    "AgentDriver", "MockDriver",
    "Task", "load_tasks", "validate_task",
]
