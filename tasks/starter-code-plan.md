# Starter scaffolds + reference solutions — rollout

## ⏩ RESUME-AFTER-COMPACT (read this first)
✅ **ROLLOUT COMPLETE — all 13 projects done, both trees each (26 trees), all verified.**
Final independent sweep (one shared venv, pytest/validate in every tree): **26/26 GREEN, 0 failed.**
No stray venvs/caches/artifacts. Nothing committed to git (awaiting user go-ahead).
Optional follow-up remaining: surface starter-code links in the portal (see bottom).
- Copy the pattern from a finished exemplar: `starter-code/phase-00-foundations/` (simple) and
  `starter-code/phase-03-automation/` (has a lab TODO + CI). Reference versions sit in
  `reference-solutions/phase-0X-.../`.
- Verify EVERY project before marking done: make a throwaway venv, `pip install pydantic pytest`
  (+ rich for CLIs), run `pytest` in BOTH trees, and run the CLI once. Clean up venv +
  __pycache__/.pytest_cache after. Gotchas already hit: force `sys.stdout.reconfigure(encoding="utf-8")`
  in any CLI that prints emoji (Windows cp1252); don't verify with `/tmp/...` paths (MSYS mangles them) —
  use paths inside the project dir.
- Nothing is committed to git yet (user hasn't asked). The React portal under `portal/` is separate
  and finished (see its README); this rollout is only the curriculum code.
- Phase 4 spec: `AgentDriver` base + `Trace`/`Span` schema (the contract) + a `MockDriver` +
  an OTel-span exporter stub. Lab TODOs = implement a real driver + the OTel exporter. Fully mockable.



Goal: for every project, ship BOTH (1) a starter scaffold (skeleton + TODOs + a passing
pytest) and (2) a finished reference solution. Two parallel trees:
- `starter-code/phase-XX-.../`        ← students copy this, fill the TODOs
- `reference-solutions/phase-XX-.../`  ← the finished version ("try first, peek after")

## Conventions (locked by the Phase 0 exemplar)
- Python 3.11+, flat package layout, `python -m <pkg>` runnable.
- A keyless offline/mock path (FakeProvider-style) so it runs + tests pass with **no API keys / no SDKs**.
- Real integrations **lazy-imported**; the run loop **captures errors as data** (never crashes).
- Each folder: README (one-command smoke run), pyproject.toml, .env.example, .gitignore, tests/.
- Verify: `pytest` green on a clean venv with only the light deps.

## Progress
- [x] **Phase 0 — Provider Comparison CLI** — scaffold (3 tests) + reference (4 tests). Verified: pytest green, CLI runs offline, real path degrades gracefully. ✅

## Progress (cont.)
- [x] **Phase 2 — Manual Eval Craft** — scaffold (7 tests) + reference (8 tests). Verified:
      pytest green, CLI prints per-category pass-rate + Wilson CI; McNemar + position-swap done. ✅

- [x] **Phase 3 — Eval Automation** — scaffold (4 tests) + reference (6 tests) + GitHub
      Actions workflow. Lab TODOs = regression gate + RAG triad. Verified: pytest green,
      `run`→`gate` passes on good run and FAILS (exit 1) on a regression. Fixed 2 real bugs
      (stopword-inflated groundedness; Windows cp1252 emoji crash → utf-8 stdout). ✅

- [x] **Phase 4 — Driver & Capture** — scaffold (4 tests) + reference (5 tests). Trace/Span
      schema (the contract), AgentDriver + MockDriver + TraceBuilder + replay done; lab TODOs =
      SubprocessDriver + OTel export. Verified: pytest green, capture→replay works (scores a
      saved trace, no agent run), SubprocessDriver drives a real subprocess. No bugs. ✅

- [x] **Phase 5 — Full Harness (CAPSTONE)** — scaffold (7 tests) + reference (14 tests).
      6-layer `agent_harness` pkg: arm-aware MockDriver (baseline/control/treatment),
      trajectory + end_state + injectable judge (position-swap), orchestration grid
      (budget + retry), report (per-arm table + Wilson CI + paired McNemar). Lab TODOs =
      trajectory cost/refusal + retry policy (transient-yes/logic-no). Verified: pytest
      green both trees; `run`→`report` shows treatment 58% cheaper, same 80% pass-rate,
      McNemar p=1.000 (no correctness regression). Fixed 1 test-fixture bug (fake judge
      length parse polluted by trailing prompt text). ✅

## Remaining — FINAL BATCH (built in parallel; verify each report)
Fully verifiable here (pure-Python eval logic, mockable) — built by parallel agents:
- [x] Phase 6 — `eval_prod`: PSI+mean-shift drift, ASR+Wilson, canary promote/hold gate +
      canary.yml. scaffold 7 / ref 17 tests. Lab TODOs = PSI + promotion decision. CLI: holds
      caveman-v2 (−15pp, PSI 25.06, ASR 15%>ceiling, exit 1), clean case promotes. Fixed 1
      fixture (small-sample PSI binning noise → 40-pt sets). ✅
- [x] Phase 7 — `react_agent`: ReAct loop + safe-ast tools + trajectory judge. scaffold 10 /
      ref 19 tests. Lab TODOs = action-parse loop + efficiency_score. CLI: direct=1.00 vs
      wander=0.60 efficiency on same correct answer. No bugs. ✅
- [x] Add-on RAG — `rag_eval`: P@k/recall/MRR/nDCG + triad (stopword-guarded) + retrieval-vs-
      generation attribution. scaffold 10 / ref 18 tests. Lab TODOs = nDCG + groundedness. CLI:
      q3 perfect retrieval but grounded 0.00 → generation_failure; q4 recall 0 → retrieval_
      failure. Fixed 1 test premise (all-stopword answer vacuously grounded). ✅
- [x] Add-on Red-team — `redteam`: 5 attack classes, ASR+Wilson, TUA. scaffold 8 / ref 12
      tests. CLI: vulnerable ASR 100% vs robust 0%. No bugs. ✅
- [x] Add-on Multimodal — `multimodal_eval`: WER + latency/TTFT + media-safety. scaffold 8 /
      ref 12 tests. CLI: WER 0.111, OCR 95.3%, safety refusal 100% (false-accepts when off).
      WER math hand-verified. No bugs. ✅
- [x] Add-on Prod eval-in-CI — `eval_ci`: append-only history + rolling baseline + regression
      gate + drift monitor + markdown dashboard + eval-ci.yml. scaffold 8 / ref 16 tests. Lab
      TODOs = rolling baseline + gate decision. CLI: clean PASS(exit0) / regressed FAIL(exit1,
      PSI 26.66); dashboard renders utf-8 emoji. No bugs. ✅

Structure-only (config/templates, stdlib `validate.py` smoke check):
- [x] **Phase 1 — sample `.claude/` toolkit** — CLAUDE.md, settings.json, SKILL.md,
      sub-agent, PreToolUse secret-hook, MCP server stub, validate.py. Scaffold TODOs =
      hook secret-scan + MCP run_eval. Verified: scaffold validate OK; reference validate
      9/9 (hook blocks a key → exit 2, MCP returns pass-rate). ✅
- [x] **Phase 8 — portfolio + case studies** — index.html, case-study TEMPLATE + 3,
      resume, interview system-design-defense, validate.py. Reference = filled worked
      example (persona "Alex Rivera", 58% headline). Verified: scaffold 19/19; reference
      asserts no placeholders left + headline carries a number. ✅

## Optional follow-up
- [x] Surface these in the portal — DONE (bundled .zip downloads). `scripts/build-starter-zips.mjs`
      zips all 26 trees → `public/downloads/*.zip` + `manifest.json` (wired into predev/prebuild
      via `npm run assets`). `components/StarterCode.jsx` renders "Starter scaffold / Reference
      solution" download buttons; added to PhaseView (per phase) + Addons (per add-on). Verified:
      build OK, zips served (HTTP 200, application/zip, valid), puppeteer DOM check 6/6 links render.
      `public/downloads/` gitignored (regenerated on build).
