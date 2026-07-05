"""Layer 3 — Arms. Isolate ONE variable so any measured difference is attributable.

Three arms, three states:
  baseline  — the agent with no extra system instructions
  control   — a NEUTRAL prompt of ~similar length (proves it's *this* prompt, not *any* prompt)
  treatment — the skill under test (e.g. the "caveman" terse-output instruction)

In the real harness `Arm.configure()` writes instruction files into a per-run tempdir
and returns env vars for the Copilot-CLI driver. Here — to stay keyless and deterministic —
each arm carries a behaviour `profile` the MockDriver reads: `turns`, `tokens_per_turn`,
and a token `verbosity`. Treatment is terse (fewer turns, shorter answers); the control is
about as long as baseline. Correctness is intentionally NOT changed by the arm — the whole
point is to see whether the skill cuts *cost* without hurting *correctness*.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class Arm:
    name: str
    turns: int            # how many llm turns the mock agent takes
    tokens_per_turn: int  # output tokens per turn (the caveman lever)
    prompt_tokens: int    # system-instruction tokens this arm prepends (length confound control)


ARMS: Dict[str, Arm] = {
    # baseline: no system instructions, ordinary verbosity
    "baseline":  Arm("baseline",  turns=6, tokens_per_turn=120, prompt_tokens=0),
    # control: a neutral prompt of ~caveman length; verbosity ~ baseline
    "control":   Arm("control",   turns=6, tokens_per_turn=115, prompt_tokens=180),
    # treatment: terse skill — fewer turns, shorter answers, same-ish prompt length as control
    "treatment": Arm("treatment", turns=4, tokens_per_turn=60,  prompt_tokens=190),
}
