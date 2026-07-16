#!/usr/bin/env python3
"""The runner and the scorer. Run me: `python eval.py`

Reading order for Phase 2:
  Module 1 -> dataset.py (Input + Expected), sut.py (SUT), score() below (Scorer)
  Module 3 -> sut.py's PROMPTS dict, then the report at the bottom of this file
"""

from __future__ import annotations

from collections import defaultdict

from dataset import TASKS, Task
from sut import ARMS, prompt_for, run_arm

SEED = 1234


def score(task: Task, answer: str) -> bool:
    """The Scorer: did the SUT get it right?

    Exact match after normalisation. This is scoring method #1 of the five in Module 2 —
    the cheapest and the most brittle. It works here only because the answers are short
    and canonical. The moment answers become prose, this breaks and you need a property
    scorer or a calibrated judge instead.
    """
    return answer.strip().lower() == task.expected.strip().lower()


def run_all() -> dict[str, list[bool]]:
    """Run every arm over every task.

    Two properties make this a PAIRED design, and both matter:
      1. every arm sees the identical task list, in identical order;
      2. the seed is fixed and shared.
    Pairing is what earns you McNemar's test in Module 5. Unpaired arms throw away most
    of your statistical power for free.
    """
    return {
        arm: [score(t, run_arm(t, arm, seed=SEED)) for t in TASKS]
        for arm in ARMS
    }


def pass_rate(results: list[bool]) -> float:
    return sum(results) / len(results) if results else 0.0


def by_category(results: list[bool]) -> dict[str, float]:
    buckets: dict[str, list[bool]] = defaultdict(list)
    for task, ok in zip(TASKS, results):
        buckets[task.category].append(ok)
    return {cat: pass_rate(vals) for cat, vals in sorted(buckets.items())}


def main() -> None:
    results = run_all()
    rates = {arm: pass_rate(r) for arm, r in results.items()}

    print(f"\nThree-arm eval — N={len(TASKS)} tasks, seed={SEED}, SUT=deterministic fake")
    print("=" * 66)

    print("\nPrompts actually sent (audit these — is the control really length-matched?):")
    sample = TASKS[0]
    for arm in ARMS:
        text = prompt_for(sample, arm)
        # Word count is a rough stand-in for tokens; good enough to see the match.
        print(f"\n  [{arm}]  ~{len(text.split())} words")
        print(f"    {text}")

    print("\n\nPass rate by arm")
    print("-" * 66)
    for arm in ARMS:
        bar = "#" * int(rates[arm] * 40)
        print(f"  {arm:<10} {rates[arm]:>6.1%}  {bar}")

    naive = rates["treatment"] - rates["baseline"]
    honest = rates["treatment"] - rates["control"]
    placebo = rates["control"] - rates["baseline"]

    print("\n\nThe same experiment, read two ways")
    print("-" * 66)
    print(f"  treatment - baseline   = {naive:+.1%}   <- what the blog post reports")
    print(f"  control   - baseline   = {placebo:+.1%}   <- placebo: a longer prompt, no technique")
    print(f"  treatment - control    = {honest:+.1%}   <- the technique's REAL effect")

    if placebo != 0:
        share = placebo / naive if naive else 0
        print(f"\n  {share:.0%} of the headline '+{naive:.0%}' is explained by prompt length alone.")
    print("  Two arms cannot separate these. That is why the third arm exists.")

    print("\n\nPer-category pass rate (Module 8 clusters failures here)")
    print("-" * 66)
    cats = by_category(results["baseline"]).keys()
    print(f"  {'category':<12}" + "".join(f"{a:>12}" for a in ARMS))
    for cat in cats:
        row = f"  {cat:<12}"
        for arm in ARMS:
            row += f"{by_category(results[arm])[cat]:>11.0%} "
        print(row)

    print("\n" + "=" * 66)
    print("Honest limitations (Module 9 — vague limitations are propaganda):")
    print(f"  * N={len(TASKS)} is far too small to publish. A ~{honest:.0%} effect is")
    print("    invisible at this N. Module 5 makes you compute the detectable")
    print("    minimum instead of guessing at it.")
    print("  * No confidence intervals here, on purpose — you add Wilson intervals")
    print("    yourself in Module 5. Bare point estimates are what you learn to distrust.")
    print("  * The SUT is a seeded fake. Real LLM variance is messier.")
    print("  * Exact-match scoring only; real answers need a property scorer or judge.\n")


if __name__ == "__main__":
    main()
