"""End-state scoring — WAS the result correct.

A property scorer answers a definable question about the final state. In a real harness
that's `pytest` on the post-agent repo, or `grep` that the old symbol is gone. Here — keyless
and deterministic — the property is "does the final answer contain the expected substring".
Same shape: a scorer takes what it needs and returns {passed: bool, ...}.
"""
from __future__ import annotations

from typing import Dict

from ..tasks import Task
from ..trace import Trace


def keyword_contains(trace: Trace, expected: str) -> Dict:
    ok = expected.lower() in trace.final_output.lower()
    return {"passed": ok, "expected": expected}


# name -> scorer. Real harnesses register pytest_passes / grep_absent / file_exists here.
SCORERS = {
    "keyword_contains": keyword_contains,
}


def score_end_state(task: Task, trace: Trace) -> Dict:
    """Dispatch to the task's property scorer. Returns {passed: bool, ...}.

    Note the three-state verdict: True, False, or None for "not scored". An unknown
    scorer name is a bug in your task file, not the agent failing — recording it as
    False would blame the system under test for your typo, and crashing would throw
    away every completed run in the sweep. Neither pass nor fail; capture and continue.
    """
    fn = SCORERS.get(task.end_state_check)
    if fn is None:
        return {
            "passed": None,
            "expected": task.expected,
            "error": (
                f"unknown end_state_check {task.end_state_check!r} on task {task.id!r} "
                f"— known: {sorted(SCORERS)}"
            ),
        }
    return fn(trace, task.expected)
