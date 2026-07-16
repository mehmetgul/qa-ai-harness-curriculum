"""The SUT (system under test) and the three arms.

This is the file worth reading twice. It is where the three-arm design lives.

The SUT is a DETERMINISTIC FAKE — a seeded hash, not an LLM. You are here to read the
experiment design, not to spend money. Every number this produces is reproducible on any
machine, forever, for $0. (A real SUT goes here in your own capstone; the arms structure
around it does not change.)
"""

from __future__ import annotations

import hashlib

from dataset import Task

# ---------------------------------------------------------------------------
# The three arms.
#
# Module 3's central claim: you cannot interpret `treatment` without `control`.
#
#   baseline   — no prompt engineering. The floor.
#   control    — a LENGTH-MATCHED PLACEBO. Same token budget as treatment, but the
#                extra words carry no technique. This is the arm everyone skips, and
#                skipping it is how "+30%!" gets published.
#   treatment  — the actual technique under test.
#
# If control ≈ treatment, your technique did nothing; the prompt length did it.
# ---------------------------------------------------------------------------

PROMPTS: dict[str, str] = {
    "baseline": "{q}",
    # Length-matched to treatment (~28 tokens of scaffolding) but deliberately
    # content-free: it tells the model to be careful without telling it HOW.
    # Matching within +/-20% is the bar Phase 5 Module 3 holds you to.
    "control": (
        "Please consider the following question carefully and thoroughly before you "
        "respond, taking whatever time you need to arrive at a good answer. "
        "Question: {q}"
    ),
    # The technique under test: explicit decomposition + verification.
    "treatment": (
        "Break the problem into steps. Solve each step. Then verify your result by "
        "working backwards from it before committing to a final answer. "
        "Question: {q}"
    ),
}

ARMS = list(PROMPTS)


def _draw(task: Task, arm: str, seed: int) -> float:
    """A stable pseudo-random draw in [0, 1) for this (task, arm, seed).

    Hash-based rather than `random` so results never depend on call order or on
    interpreter version — the same reproducibility discipline the reference harness
    enforces in Phase 5.
    """
    key = f"{seed}:{arm}:{task.id}".encode()
    digest = hashlib.sha256(key).digest()
    return int.from_bytes(digest[:8], "big") / 2**64


# Rigged effect sizes. These encode the lesson:
#
#   baseline  -> control    = +28pp   <- the placebo effect of a longer prompt
#   control   -> treatment  =  +2pp   <- the technique's REAL contribution
#   baseline  -> treatment  = +30pp   <- the number the vendor's blog post reports
#
# The naive two-arm read (+30pp) is 14x the honest three-arm read (+2pp).
_SKILL: dict[str, float] = {
    "baseline": 0.50,
    "control": 0.78,
    "treatment": 0.80,
}

# Wordy questions benefit more from any scaffolding at all — a realistic wrinkle that
# gives Module 8's failure-clustering something true to find.
_CATEGORY_BONUS: dict[str, float] = {
    "arithmetic": 0.00,
    "units": 0.00,
    "ordering": -0.05,
    "wordy": 0.05,
}


def run_arm(task: Task, arm: str, seed: int = 1234) -> str:
    """Return the SUT's answer for one task under one arm.

    Note what this signature does NOT take: a scorer. The SUT produces an answer and
    stops. Scoring is somebody else's job (`eval.py`). Keeping them apart is what lets
    you re-score captured runs later without paying to re-run them — the idea Phase 4
    Module 7 builds replay on top of.
    """
    if arm not in PROMPTS:
        raise ValueError(f"unknown arm {arm!r} — expected one of {ARMS}")

    threshold = _SKILL[arm] + _CATEGORY_BONUS.get(task.category, 0.0)
    return task.expected if _draw(task, arm, seed) < threshold else "I'm not sure."


def prompt_for(task: Task, arm: str) -> str:
    """The exact prompt text sent for this arm — logged so a reader can audit it.

    Phase 2 Module 9: if your report does not contain the literal prompts, nobody can
    check whether your control was really length-matched, and your result is a claim
    rather than evidence.
    """
    return PROMPTS[arm].format(q=task.question)
