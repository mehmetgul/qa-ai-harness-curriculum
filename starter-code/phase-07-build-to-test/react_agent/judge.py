"""Layer 4 — the judge. Grades a trajectory on two axes:

  * end_state  — did `final_answer` contain the expected answer? (deterministic substring)
  * efficiency — a 0..1 *process* score: correct AND lean (few steps, right tool) -> ~1.0;
                 correct but wandering -> lower; wrong -> 0.0.  (This is TODO #2.)

The fuzzy correctness path (`judge_answer`) takes an injectable `judge_fn`, exactly like the
Phase 5 judge: pass your own callable in tests; leave it None and it lazy-imports Anthropic.
"""
from __future__ import annotations

import json
import re
from typing import Callable, Dict, Optional

from .agent import Trajectory

JudgeFn = Callable[[str], str]  # prompt -> raw model text

# efficiency knobs — tune these and watch the wander task's score move.
STEP_PENALTY = 0.2        # subtracted per step beyond `ideal_steps`
WRONG_TOOL_PENALTY = 0.4  # subtracted once if the ideal tool was never used


def check_end_state(traj: Trajectory, expected: str) -> bool:
    """Deterministic correctness: expected answer appears in the final answer (case-insensitive)."""
    return expected.strip().lower() in (traj.final_answer or "").strip().lower()


def efficiency_score(traj: Trajectory, correct: bool,
                     ideal_steps: int = 1, ideal_tool: str = "") -> float:
    """Process score in [0, 1]. TODO #2 — combine correctness with a step/tool penalty.

    Contract:
      * a WRONG answer scores 0.0 (no efficiency credit for the wrong destination);
      * a CORRECT answer starts at 1.0, then loses `STEP_PENALTY` for each step beyond
        `ideal_steps`, and loses `WRONG_TOOL_PENALTY` if `ideal_tool` was never used;
      * clamp the result into [0.0, 1.0].
    Until implemented, this returns the placeholder 0.0 (so the judge is "blind" to process).
    """
    # TODO(lab-6): implement the formula in the docstring above using
    #   traj.step_count(), traj.tools_used(), STEP_PENALTY and WRONG_TOOL_PENALTY.
    return 0.0


def grade(traj: Trajectory, expected: str, ideal_steps: int = 1,
          ideal_tool: str = "") -> Dict:
    """Full verdict: end-state pass/fail + efficiency process score + the evidence."""
    end_pass = check_end_state(traj, expected)
    eff = efficiency_score(traj, end_pass, ideal_steps, ideal_tool)
    return {
        "verdict": "pass" if end_pass else "fail",
        "end_state_pass": end_pass,
        "efficiency": eff,
        "step_count": traj.step_count(),
        "tools_used": traj.tools_used(),
        "final_answer": traj.final_answer,
    }


# --- fuzzy correctness path (injectable judge_fn; keyless in tests) -------------------

def _default_judge_fn(model: str = "claude-3-5-sonnet-20241022") -> JudgeFn:
    def call(prompt: str) -> str:
        import anthropic  # lazy: only needed on the live path
        client = anthropic.Anthropic()
        resp = client.messages.create(
            model=model, max_tokens=256,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.content[0].text
    return call


def _extract_json(text: str) -> Dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            try:
                return json.loads(m.group())
            except json.JSONDecodeError:
                pass
    return {}


JUDGE_PROMPT = """You are grading whether an agent's answer is correct.

QUESTION: {task}

EXPECTED ANSWER: {expected}

AGENT ANSWER: {answer}

Is the agent answer correct? Respond ONLY with JSON:
{{"correct": true | false, "reasoning": "<one sentence>"}}"""


def judge_answer(task: str, answer: str, expected: str,
                 judge_fn: Optional[JudgeFn] = None) -> Dict:
    """Fuzzy correctness for open-ended answers (substring match isn't enough)."""
    fn = judge_fn or _default_judge_fn()
    raw = fn(JUDGE_PROMPT.format(task=task, expected=expected, answer=answer))
    data = _extract_json(raw)
    if "correct" not in data:
        return {"correct": False, "reasoning": "JUDGE FAILED TO PARSE", "raw": raw[:200]}
    return data
