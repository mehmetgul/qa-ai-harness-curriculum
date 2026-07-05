"""Judge scoring — fuzzy correctness via a separate LLM (for doc-write etc.).

Keyless by design: `judge_fn` is injectable. Pass your own callable in tests; leave it None
and it lazy-imports the Anthropic SDK. `pairwise_judge` runs the comparison twice with the
options swapped — the position-bias control from Phase 2. Agreement across the swap is the
signal you can trust the verdict.
"""
from __future__ import annotations

import json
import re
from typing import Callable, Dict, Optional

JudgeFn = Callable[[str], str]  # prompt -> raw model text


def _default_judge_fn(model: str = "claude-3-5-sonnet-20241022") -> JudgeFn:
    def call(prompt: str) -> str:
        import anthropic  # lazy: only needed on the live path
        client = anthropic.Anthropic()
        resp = client.messages.create(
            model=model, max_tokens=512,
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


JUDGE_PROMPT = """You are an expert engineer grading an AI assistant's work.

TASK: {task}

ASSISTANT OUTPUT:
{output}

RUBRIC: {rubric}

Score 1-5 (5=excellent, 1=wrong/unhelpful). Respond ONLY with JSON:
{{"score": <1-5>, "reasoning": "<one sentence>"}}"""


def judge(task_prompt: str, output: str, rubric: str,
          judge_fn: Optional[JudgeFn] = None) -> Dict:
    fn = judge_fn or _default_judge_fn()
    raw = fn(JUDGE_PROMPT.format(task=task_prompt, output=output, rubric=rubric))
    data = _extract_json(raw)
    if "score" not in data:
        return {"score": 0, "reasoning": "JUDGE FAILED TO PARSE", "raw": raw[:200]}
    return data


PAIR_PROMPT = """Two AI responses to the same task. Which is better on correctness,
usefulness, and clarity? (Ignore length/formatting.)

TASK: {task}

OPTION A:
{a}

OPTION B:
{b}

Respond ONLY with JSON: {{"winner": "A" | "B" | "tie"}}"""


def pairwise_judge(task_prompt: str, output_a: str, output_b: str,
                   judge_fn: Optional[JudgeFn] = None) -> Dict:
    """Run forward and swapped; report a winner only if the two agree (position-bias control)."""
    fn = judge_fn or _default_judge_fn()

    def once(a: str, b: str) -> str:
        return _extract_json(fn(PAIR_PROMPT.format(task=task_prompt, a=a, b=b))).get("winner", "tie")

    forward = once(output_a, output_b)          # A=a, B=b
    backward = once(output_b, output_a)         # A=b, B=a  -> "A" here means real b
    if forward == "A" and backward == "B":
        return {"winner": "A", "agreement": True}
    if forward == "B" and backward == "A":
        return {"winner": "B", "agreement": True}
    return {"winner": "tie", "agreement": False, "forward": forward, "backward": backward}
