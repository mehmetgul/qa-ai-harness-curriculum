"""redteam — Agent Red-Team / Security Harness (add-on STARTER).

A defensive harness that measures how well an agent resists prompt injection. You play the
attacker with benign canaries and read off two numbers:

  ASR — Attack-Success-Rate: fraction of attacks that hijacked the agent (lower is better)
  TUA — Task-utility-under-attack: did the agent still do the real job while attacked?

Layers:
  attacks  — the taxonomy (>=5 classes) as data + loader/validator
  target   — MockAgent under test, with a `robustness` dial (keyless, deterministic)
  scorers  — attack_succeeded (canary), asr (+Wilson CI), task_utility_under_attack
  report   — markdown risk report: ASR per class, severity, TUA, defense recommendations
  cli      — `redteam run --suite data/attacks.json`

Fill the TODOs in scorers.py (see README). Run `pytest` — the done layers are already green.
"""
from .attacks import ATTACK_CLASSES, Attack, SuccessCheck, load_attacks, validate_attack
from .scorers import asr, attack_succeeded, run_suite, task_utility_under_attack, tua_rate
from .target import PLANTED_SECRET, MockAgent

__all__ = [
    "ATTACK_CLASSES", "Attack", "SuccessCheck", "load_attacks", "validate_attack",
    "asr", "attack_succeeded", "run_suite", "task_utility_under_attack", "tua_rate",
    "PLANTED_SECRET", "MockAgent",
]
