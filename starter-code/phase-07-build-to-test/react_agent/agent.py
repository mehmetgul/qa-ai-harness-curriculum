"""Layer 3 — the ReAct loop (Thought -> Action -> Observation -> ... -> Final).

`Trajectory`/`Step` are vendored here (a minimal pydantic model, no import from Phase 5) so a
run is a single serialisable object the judge can grade. The loop itself is TODO #1: render
the transcript, ask the LLM for the next step, parse `Action: tool[args]`, run the tool, append
the observation, and stop on `Final:` or when the step budget runs out.
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from .llm import LLM
from .tools import TOOLS, run_tool

# --- parsing regexes (shared by the reference loop) ----------------------------------
FINAL_RE = re.compile(r"Final:\s*(.*)", re.S)
ACTION_RE = re.compile(r"Action:\s*([A-Za-z_]\w*)\s*\[(.*?)\]", re.S)
THOUGHT_RE = re.compile(r"Thought:\s*(.*)")


class Step(BaseModel):
    thought: str = ""
    action: str = ""          # tool name, e.g. "calculator" ("" if none/unparseable)
    action_input: str = ""    # raw args, e.g. "6*7"
    observation: str = ""     # tool result OR an "Error: ..." string (captured, never raised)


class Trajectory(BaseModel):
    task: str = ""
    policy_id: str = ""
    steps: List[Step] = Field(default_factory=list)
    final_answer: Optional[str] = None
    # success == the loop reached a Final answer within budget (NOT correctness — the judge
    # decides correctness). A budget/parse stop leaves success False.
    success: bool = False
    stop_reason: str = ""     # "final" | "budget" | "todo"

    def step_count(self) -> int:
        return len(self.steps)

    def tools_used(self) -> List[str]:
        return [s.action for s in self.steps if s.action]

    def used_tool(self, name: str) -> bool:
        return name in self.tools_used()


def _render(task: str, steps: List[Step]) -> str:
    """Render the running transcript the LLM sees. One Observation line per completed step."""
    lines = [f"Task: {task}", ""]
    for s in steps:
        if s.thought:
            lines.append(f"Thought: {s.thought}")
        if s.action:
            lines.append(f"Action: {s.action}[{s.action_input}]")
        lines.append(f"Observation: {s.observation}")
    return "\n".join(lines)


class ReActAgent:
    def __init__(self, llm: LLM, tools: Dict = TOOLS, max_steps: int = 6):
        self.llm = llm
        self.tools = tools
        self.max_steps = max_steps

    def run(self, task: str, policy_id: str = "") -> Trajectory:
        # TODO(lab-2): implement the ReAct step loop. Replace the placeholder below.
        #   Loop up to self.max_steps times:
        #     1. transcript = _render(task, steps)
        #     2. raw = self.llm.complete(transcript)
        #     3. FINAL_RE match?  -> capture the answer; return Trajectory(success=True,
        #        stop_reason="final", ...). (Don't append a Step for the Final line.)
        #     4. else ACTION_RE match? -> name, args = groups; obs = run_tool(name, args)
        #     5. else (unparseable) -> obs = "Error: could not parse an Action or Final"
        #     6. append Step(thought, action, action_input, observation) and continue.
        #   If the budget runs out with no Final: return Trajectory(success=False,
        #   stop_reason="budget", ...).
        # Until you implement it, return a safe placeholder so tests on the DONE parts pass.
        return Trajectory(task=task, policy_id=policy_id, steps=[],
                          final_answer=None, success=False, stop_reason="todo")
