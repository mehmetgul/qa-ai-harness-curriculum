"""react_agent — a tiny ReAct agent + a judge that grades its trajectory (Phase 7, STARTER).

The harness comes back on your OWN creation: you build a minimal agent, then TEST it.

Modules (bottom -> top):
  1. tools   — a keyless tool registry (calculator, search); errors are DATA, never raised
  2. llm      — LLM interface + scripted MockLLM (deterministic) + RealLLM stub (lazy openai)
  3. agent    — the ReAct loop + vendored Trajectory/Step model
  4. judge    — end-state correctness + a 0..1 trajectory-efficiency score
  5. cli       — `react run <task>`: trajectory + judge verdict

Fill the 2 TODOs (see README):
  * agent.py  -> ReActAgent.run   (parse Action: tool[args], dispatch, loop until Final)
  * judge.py  -> efficiency_score (correctness + step/tool penalty -> 0..1)
Run `pytest` — the DONE parts (tools, llm, models, end-state) are already green.
"""
from .agent import ReActAgent, Step, Trajectory
from .judge import check_end_state, efficiency_score, grade, judge_answer
from .llm import LLM, MockLLM, RealLLM
from .tasks import Task, find_task, load_tasks
from .tools import TOOLS, Tool, run_tool

__all__ = [
    "ReActAgent", "Step", "Trajectory",
    "check_end_state", "efficiency_score", "grade", "judge_answer",
    "LLM", "MockLLM", "RealLLM",
    "Task", "find_task", "load_tasks",
    "TOOLS", "Tool", "run_tool",
]
