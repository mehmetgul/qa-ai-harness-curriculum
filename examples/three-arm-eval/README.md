# A worked three-arm eval (~200 LOC, no deps, no API keys)

**What this is:** a small, complete, honestly-labelled *teaching example* of a
three-arm eval, written for this bootcamp. You dissect it in **Phase 2 Module 1**
(anatomy of an eval) and **Phase 2 Module 3** (three-arm design).

**What this is not:** it is not a real product's eval suite. Earlier drafts of Phase 2
pointed at a folder on the author's own laptop that no learner ever had — which broke
both modules and violated bootcamp principle #2 (*reproducibility first*). This replaces
it with something anyone can clone and run. `scripts/check_reproducibility.py` now fails
the build if that class of reference ever comes back.

The SUT here is a **deterministic fake**, not an LLM. That is deliberate: you are here to
read the *experiment design*, not to buy tokens. It costs $0 and runs in under a second.

## Run it

```bash
python eval.py
```

No venv, no pip install, no keys. Python 3.9+.

## The lesson (Module 3)

The fake SUT is rigged to reproduce the single most common dishonest benchmark claim —
the one Phase 2 Module 3 opens with. A vendor blog says:

> "Our prompt technique improved accuracy by **30 percentage points**!"

Run `eval.py` and read the output. The three arms tell a different story:

| Arm | What it is | Designed skill | **Observed** (N=40, seed 1234) |
|---|---|---|---|
| `baseline` | no prompt engineering at all | 50% | **42.5%** |
| `control` | a *length-matched placebo* — same token budget, no technique | 78% | **80.0%** |
| `treatment` | the vendor's actual technique | 80% | **82.5%** |

The vendor compared **treatment vs baseline** and reported **+40pp**. But almost all of
that came from *writing a longer prompt at all* — which the control also does. The real
effect attributable to the technique is **treatment − control = +2.5pp**, and at this
sample size that is not distinguishable from noise. The script prints it bluntly:
**94% of the headline is explained by prompt length alone.**

**Two arms cannot tell you this.** That is the whole reason the third arm exists.

### The second lesson, which is free

Look again at the two right-hand columns. The SUT is *rigged* to a 50/78/80 split — those
thresholds are hard-coded in `sut.py`. Yet the eval observes 42.5/80/82.5. Nothing is
broken: that gap is **sampling noise at N=40**, and it is large enough that the headline
effect reads +40pp when the design says +30pp.

Sit with that. Even with a *deterministic, rigged, noise-free* SUT whose true effect you
personally hard-coded, N=40 misestimates the headline by 10 percentage points. Now
imagine a real LLM, real variance, and a number you *don't* already know.

This is why Phase 2 Module 5 makes you compute a minimum detectable effect instead of
eyeballing a bar chart, and why "we ran 40 cases and saw +40%" is not a finding.

## What to look for while reading

Module 1 — find the four parts of any eval, and notice they are separable:

| Part | Where |
|---|---|
| Input | `TASKS` in `dataset.py` |
| SUT (system under test) | `run_arm()` in `sut.py` |
| Expected | `expected` field on each task |
| Scorer | `score()` in `eval.py` |

Module 3 — the design decisions worth stealing:

- **The control is length-matched** (`sut.py`). If your control prompt is 10 tokens and
  your treatment is 200, you are measuring prompt length, not your technique.
- **Every arm sees identical tasks in identical order** — this is a *paired* design, which
  is what makes McNemar's test the right choice later (Phase 2 Module 5).
- **The seed is explicit and recorded.** Re-running gives the same numbers; a result you
  cannot reproduce is not a result.
- **The headline is the arm *difference*, not the arm *score*.** A pass rate on its own
  is unfalsifiable marketing.

## Deliberate limitations (read these — they are part of the lesson)

Phase 2 Module 9 teaches that vague limitations sections are propaganda. So:

- **N=40 is too small to publish.** It is sized to run instantly, not to be defensible.
  A ~2pp effect at N=40 is invisible; you would need a far larger N to detect it. Phase 2
  Module 5 makes you compute that number instead of guessing.
- **The SUT is fake.** Real LLM variance is messier than a seeded hash.
- **One scorer, exact-match.** Real evals need property scorers or a calibrated judge
  (Module 2, Module 4).
- **No confidence intervals here.** Deliberately — you add Wilson intervals yourself in
  Module 5. The numbers above are bare point estimates, which is exactly the thing the
  bootcamp trains you to distrust.
