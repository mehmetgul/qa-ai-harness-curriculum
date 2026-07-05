"""Layer 2 — the LLM. An `LLM` interface + a scripted, keyless `MockLLM`.

The whole agent is testable offline because `MockLLM` is a *deterministic policy*: given the
running transcript it emits the next step as text — `Thought: ...\nAction: calculator[6*7]`
and eventually `Final: 42`. It picks the step by counting how many `Observation:` lines are
already in the transcript, so the same transcript always yields the same next step (reproducible).

`RealLLM` is a stub that lazy-imports `openai` INSIDE `complete` — never called in tests, so
`pytest` stays green with only `pydantic` + `pytest` installed.
"""
from __future__ import annotations

from typing import Dict, List, Optional

SYSTEM_PROMPT = (
    "You are a ReAct agent. Each turn, emit exactly one of:\n"
    "  Thought: <reasoning>\n  Action: <tool>[<args>]\n"
    "or, when you know the answer:\n"
    "  Thought: <reasoning>\n  Final: <answer>\n"
    "Available tools: calculator[expr], search[query]."
)


class LLM:
    """Interface: given the running transcript, return the next raw step text."""

    def complete(self, transcript: str) -> str:  # pragma: no cover
        raise NotImplementedError


# --- scripted policies: policy_id -> ordered list of raw step texts ------------------
# Each entry is what the "model" says on that step. A step that runs a tool is one line;
# the run ends when a step contains `Final:`.
POLICIES: Dict[str, List[str]] = {
    # solves "what is 6 times 7?" directly with the calculator — 1 tool step.
    "mult_direct": [
        "Thought: I should compute 6 times 7 with the calculator.\nAction: calculator[6*7]",
        "Thought: The calculator returned 42, which answers the question.\nFinal: 42",
    ],
    # looks up a fact with search — 1 tool step.
    "france_direct": [
        "Thought: I can look this fact up with search.\nAction: search[capital of France]",
        "Thought: Search says Paris.\nFinal: Paris",
    ],
    # SAME answer as mult_direct but wanders through two dead-end searches first —
    # correct end-state, worse trajectory. The judge should score its efficiency lower.
    "mult_wander": [
        "Thought: Maybe I should look up multiplication first.\nAction: search[multiplication]",
        "Thought: That was not helpful. Let me search the specific numbers.\nAction: search[6 times 7]",
        "Thought: I will just compute it directly.\nAction: calculator[6*7]",
        "Thought: Got 42.\nFinal: 42",
    ],
}


class MockLLM(LLM):
    """Deterministic, keyless policy. Scripted per `policy_id` (or pass `script` directly)."""

    def __init__(self, policy_id: str = "", script: Optional[List[str]] = None):
        self.policy_id = policy_id
        self.script = script if script is not None else POLICIES[policy_id]

    def complete(self, transcript: str) -> str:
        # step index == how many observations the agent has already recorded.
        idx = transcript.count("Observation:")
        if idx < len(self.script):
            return self.script[idx]
        return "Thought: I have no further scripted step.\nFinal: (no answer)"


class RealLLM(LLM):
    """Stub for the live path. Lazy-imports openai so tests never need the SDK or a key."""

    def __init__(self, model: str = "gpt-4o-mini"):
        self.model = model

    def complete(self, transcript: str) -> str:
        from openai import OpenAI  # lazy: only needed on the live path
        client = OpenAI()
        resp = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": transcript},
            ],
        )
        return resp.choices[0].message.content or ""
