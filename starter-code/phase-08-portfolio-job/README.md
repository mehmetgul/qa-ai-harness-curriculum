# Phase 8 starter — Portfolio & Career (templates)

The final phase makes your work *legible to people who hire*. It's not code — it's a set of
fill-in templates. Replace every `[BRACKET]` / `TODO` with your own specifics; the finished
worked example (a fictional persona shipping the Phase 5 harness) lives in
`reference-solutions/phase-08-portfolio-job/`.

```
portfolio/index.html                 # one-page site: specialty + ONE headline metric + links
case-studies/
  ├── TEMPLATE.md                    # the Problem → Approach → Result → Trade-offs structure
  ├── case-study-1-harness.md        # your capstone harness (the headline)
  ├── case-study-2-addon.md          # a second, different harness (range)
  └── case-study-3-prod.md           # production eval-in-CI (ops chops)
resume/resume.md                     # positioning: "AI Quality / Evaluation Engineer"
interview-prep/system-design-defense.md   # defend your harness under tough questions
validate.py                          # stdlib smoke check — required sections present
```

## Prove it works (no dependencies)

```bash
python validate.py     # checks every artifact exists and has its required sections
```

The reference `validate.py` additionally asserts **no `[BRACKET]`/TODO placeholders remain**
and the portfolio leads with a concrete headline number — because a portfolio with an
unfilled placeholder is worse than none.

## The one rule that matters
Within 10 seconds a hiring manager must see: **your specialty + one headline result with a
number + a link to the repo.** Everything else is below the fold. Lead with the metric —
e.g. *"cut agent cost-per-task 58% with no correctness regression, proven with a paired
McNemar test."*
