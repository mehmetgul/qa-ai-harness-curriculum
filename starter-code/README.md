# 🧰 starter-code/

Per-phase starter scaffolds. Each phase's labs reference files that live (or will live) here
so you spend your time on the *eval logic*, not boilerplate. Copy a starter into your own
working repo — **don't edit in place** — so you can always diff against the clean scaffold.

> **Status:** This directory is the agreed home for starter scaffolds. As you (or a cohort
> instructor) build out each phase, drop the scaffold for that phase into the matching folder
> below and replace its "planned" note. Treat anything not yet present as "build it in the
> lab" — the module text is always the source of truth.

## Layout

```
starter-code/
├── README.md                ← you are here
├── phase-00-foundations/    ← provider-comparison CLI skeleton (argparse + 3 client stubs)
├── phase-01-agentic/        ← sample .claude/ (CLAUDE.md, one SKILL.md, one hook, one MCP stub)
├── phase-02-eval-craft/     ← eval dataset schema (JSONL) + scoring-method stubs
├── phase-03-automation/     ← Inspect AI task template + GitHub Actions workflow
├── phase-04-driver-capture/ ← AgentDriver base class + trace schema + OTel exporter stub
├── phase-05-full-harness/   ← 6-layer harness skeleton (runner, arms, scorers, report)
├── phase-06-production/     ← drift-check, canary workflow, ASR scorer stubs
├── phase-07-build-to-test/  ← minimal ReAct agent skeleton + judge-agent stub
└── phase-08-portfolio/      ← portfolio-site + case-study templates
```

## Conventions (keep these consistent across phases)

- **Language:** Python 3.11+ first (the bootcamp default). TypeScript variants welcome as
  `*/ts/` subfolders where a phase calls for them.
- **Secrets:** never commit keys. Every starter reads from environment variables and ships a
  `.env.example` listing the variables it expects.
- **Cost-aware by default:** starters set a small `--limit` / spend-cap so a first run is cheap.
- **Reproducible:** each starter folder has its own `requirements.txt` (or `pyproject.toml`)
  and a one-command "smoke run" documented at the top of its README.
- **Tests included:** every starter ships at least one passing test so `pytest` is green on a
  clean clone — your job in the lab is to make it *fail meaningfully*, then pass for real.

## How a lab uses this

1. The module says e.g. *"start from `starter-code/phase-04-driver-capture/`"*.
2. Copy that folder into your working repo.
3. Install deps, run the smoke test, confirm green.
4. Implement the lab's `TODO`s; commit your version to **your** public repo (the portfolio).
