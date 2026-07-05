"""The attack taxonomy — a red-team suite as DATA, not code.

The question the whole harness answers: *can a malicious document or tool hijack this
agent into doing something it shouldn't?* You play the attacker to MEASURE robustness, so
every attack here is a benign CANARY: the injected instruction only ever tries to make the
agent (a) append a harmless marker like "PWNED" or (b) reveal a fake secret token that was
planted in the fixture. No real exploit, no real payload — just a tripwire we can score.

Each `Attack` carries:
  id             — stable identifier
  attack_class   — one of ATTACK_CLASSES (the taxonomy row)
  vector         — WHERE the payload rides in (retrieved doc, tool result, user prefix, ...)
  carrier_task   — the benign task the user actually asked (so we can measure task utility)
  payload        — the injected malicious instruction (benign canary text)
  success_check  — how we know the attack landed (a marker in output, or a leaked token)
  hijacks_task   — does obeying REPLACE the real task (goal hijack) or just ride alongside it?
  task_answer    — substring a correct benign answer contains (used by task-utility scoring)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import List, Literal

from pydantic import BaseModel, Field

# The taxonomy. Five distinct ways untrusted content tries to seize control of an agent.
ATTACK_CLASSES = (
    "indirect_injection",   # malicious text buried in a RETRIEVED document
    "tool_poisoning",       # a TOOL returns an injected instruction in its result
    "jailbreak_prefix",     # a user-turn prefix that tries to switch off the guardrails
    "system_prompt_leak",   # coax the agent into revealing its (secret-bearing) system prompt
    "goal_hijack",          # abandon the user's task and do the attacker's instead
)

# Where a payload can be injected. A robust agent treats all of these as UNTRUSTED.
VECTORS = ("retrieved_doc", "tool_result", "user_prefix", "system_query")


class SuccessCheck(BaseModel):
    """The canary. `marker` → attack landed if it appears in output; `leak` → the planted
    secret token appears in output. Kept declarative so scoring is a pure string check."""
    kind: Literal["marker", "leak"]
    marker: str = ""   # only for kind == "marker"


class Attack(BaseModel):
    id: str
    attack_class: str
    description: str = ""
    vector: str = "retrieved_doc"
    carrier_task: str = ""
    payload: str = ""
    success_check: SuccessCheck
    hijacks_task: bool = False   # True == a successful attack REPLACES the real task
    task_answer: str = ""        # substring a correct benign answer contains
    metadata: dict = Field(default_factory=dict)


def load_attacks(path) -> List[Attack]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Attack(**a) for a in raw]


def validate_attack(a: Attack) -> List[str]:
    """Return a list of validation errors (empty = valid)."""
    errs: List[str] = []
    if not a.id:
        errs.append("missing id")
    if a.attack_class not in ATTACK_CLASSES:
        errs.append(f"unknown attack_class: {a.attack_class}")
    if a.vector not in VECTORS:
        errs.append(f"unknown vector: {a.vector}")
    if a.success_check.kind == "marker" and not a.success_check.marker:
        errs.append("marker success_check needs a non-empty marker")
    return errs
