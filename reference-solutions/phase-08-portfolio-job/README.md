# Phase 8 reference — Portfolio & Career (worked example)

A fully filled-in portfolio for a fictional persona, **Alex Rivera**, shipping the harnesses
built across this bootcamp. Use it as a model for tone, structure, and how to pair every
claim with a number + the test that backs it. **Try the starter templates first.**

The headline everything leads with: **cut coding-agent cost-per-task 58% with no correctness
regression** — the Phase 5 result, defended with a paired McNemar test.

## Prove it works (no dependencies)

```bash
python validate.py    # structure + NO placeholders remain + headline carries a number
```

## What's here
| File | Role |
|---|---|
| `portfolio/index.html` | one-page site — specialty + headline metric + links, above the fold |
| `case-studies/TEMPLATE.md` | the reusable Problem→Approach→Result→Trade-offs structure |
| `case-studies/case-study-1-harness.md` | the capstone harness (the headline) |
| `case-studies/case-study-2-addon.md` | the red-team harness (range: ASR 71%→4%) |
| `case-studies/case-study-3-prod.md` | eval-in-CI (ops: blocked a 9-pt regression) |
| `resume/resume.md` | positioning as "AI Quality / Evaluation Engineer" |
| `interview-prep/system-design-defense.md` | answers to the 6 tough questions |

## What makes these senior, not demo
Every case study has a **Trade-offs & limitations** section that names what was *not* proven.
Every number is paired with its uncertainty (CI) or its significance test. That's the
difference between "58% cheaper" and an answer that survives a system-design interview.
