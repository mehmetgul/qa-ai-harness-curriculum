# Enhancement Plan — QA AI Harness Bootcamp

Post-critique roadmap (reviewed 2026-07-16). Four deep readers audited all 9 phases,
376 code files, and the portal; three adversarial critics then attacked the draft plan.
This is what survived. Claims below were verified against the repo, not assumed.

**Verdict:** the ideas are staff-level (three-arm length-matched design, judge calibration,
driver/capture separation, retry-only-transient, Wilson/McNemar, agent security). The
problem is a newer, better layer was bolted onto an older layer and never reconciled —
plus verifiable defects that would embarrass the course in front of its own audience.

**Killed by critique:** retargeting the capstone from Copilot CLI to Claude Code.
GitHub shipped a genuinely agentic standalone Copilot CLI (the `copilot` command,
`~/.copilot/`, looping tool use, MCP) in late 2025. The real bug is that the curriculum
*mixes* the old one-shot `gh copilot` extension with the new agent. Retargeting would
also create a vendor monoculture (build tool + SUT + judge all Claude) and blow the $100
budget on metered runs where Copilot's flat subscription is the cheapest substrate.

**Born from critique:** the curriculum must test itself (W1.4). Without it, every fix
below regresses within months — and "the curriculum evals itself" embodies the course's
own thesis.

---

## Wave 1 — Credibility fixes (mechanical, do first)

- [ ] 1.1 Fix verified code bugs
  - [ ] `debate()` non-default-after-default SyntaxError + undefined `call_llm`
        (phase-07-build-to-test.md:1104, :1108, :1113, :1121 — uses `call_llm`,
        file defines `call_claude` at :269)
  - [ ] `JUDGE_MODEL` assigned but never used; comment claims `gpt-4o` is a
        "different family from gpt-4o-mini" — same family, contradicts the
        self-preference-bias lesson being taught (phase-02:607-608)
  - [ ] P2 M7 `run.py` — add argparse to match the advertised `--arms/--models` CLI
  - [ ] P3 `snapshot_match` — missing golden returns pass; make it NOANSWER; pin
        the embedding model
  - [ ] P5 p95 — `statistics.quantiles(..., method='inclusive')` w/ guarded indexing
        (aggregate.py + markdown.py)
  - [ ] Phantom `rtk` tool: 7 occurrences across P1 M9, P2 M11, P8 M9 → plain git/jq/cat
  - [ ] P6 M4 malformed 3-col-in-2-col table rows; "five things"/six-row; "Phase 4 or 4"
  - [ ] `orchestration.py` attempts loop-variable leak; `end_state.py` KeyError →
        graceful error row
  - [ ] P8 employer list: HumanLoop wound down, Codeium→Windsurf→Cognition acquired,
        MosaicML absorbed 2023, Scale post-Meta. Regroup by function + dated caveat.
- [ ] 1.2 Fix the phase-renumber path off-by-one (every learner's artifact tree)
  - [ ] Phase 2 → 37× `phase-1/`
  - [ ] Phase 6 → 10× `phase-5/`
  - [ ] Phase 7 → 11× `phase-6/`
  - [ ] P3/P4 mixed schemes (`phase-3/`, `phase4/`, `phase3/module10/`) → one convention
- [ ] 1.3 Model modernization via a registry (NOT a shared module — that would couple
      the standalone starter zips)
  - [ ] `models.json` registry + `check-models` script
  - [ ] ~80 stale IDs (`gpt-4o-mini`, `claude-3-5-*`). Model era currently runs
        *backwards*: P0/P1 current, P2 uniformly late-2024.
  - [ ] Add current models to P5 `PRICING_USD_PER_M` — unknown model silently costs
        $0.00 today; log a warning on fallthrough.
  - [ ] Port P4 M13's "verify model currency" discipline back to P0/P2/P3.
- [ ] 1.4 **The curriculum tests itself** (durable mechanism — critique's best idea)
  - [ ] CI: compile-check every Python block in the markdown (catches `debate()` class
        of bug at authoring time)
  - [ ] CI: lint lab paths against the phase number (catches 1.2 recurring)
  - [ ] CI: check model IDs against `models.json` (catches 1.3 recurring)
  - [ ] Portal build fails when a phase parses to 0 labs / a LAB heading lacks its marker

## Wave 2 — Structural reconciliation (the real work)

- [ ] 2.1 Fix the Copilot CLI substrate honestly
  - [ ] Purge old one-shot `gh copilot suggest` refs (e.g. phase-04:67 `gh copilot --help`)
  - [ ] Author verifies `~/.copilot/session-store.db` schema + instruction injection
        (`COPILOT_CUSTOM_INSTRUCTIONS_DIRS`) against the real 2026 CLI, once
  - [ ] Add mandatory **Lab 3.0 — "verify your SUT is actually agentic"** preflight
        (does it loop? is there a trajectory? does injection take?) so learners fail fast
- [ ] 2.2 Define caveman ONCE — currently output-verbosity instruction (P0, arms.py),
      input-context compressor (P4 M10/M12, P5 M10), and both (reference code). A
      single-variable experiment cannot have three mechanisms.
- [ ] 2.4 **DISCOVERED 2026-07-16 — Phase 2 M1/M3 are non-runnable for everyone.**
      Six references across P2/P4/P5 send learners to
      `~/IdeaProjects/other-projects/caveman-main/evals/` and assert "you have it
      locally". Nobody has it — verified it does not exist on the author's own machine
      either. P2 Module 3's entire credible-eval walkthrough is built on this phantom
      folder. It also violates bootcamp principle #2 (reproducibility).
      Fix: ship `examples/three-arm-eval/` — self-contained, keyless, no-deps, honestly
      labelled as an authored teaching example (NOT caveman's real evals). Repoint the
      six references. Cannot use inspect_evals here: P2 forbids Inspect until P3.
- [ ] 2.3 Integrate the bolted-on layer
  - [ ] P6 capstone rubric grades M9–12 (agent security ASR+utility, MCP poisoning,
        governance charter, voice) — currently 13h of the best content is ungraded
  - [ ] P6 instructor pacing → 12 modules (currently stops at 8)
  - [ ] P2 capstone identity: M1–9 build text-to-SQL, M10–11 assume caveman/Copilot data
        the learner never produced. Commit to text-to-SQL; rewrite M10–11 examples.
  - [ ] P0 M10 Inspect AI lab → raw SDK (Inspect is a Phase 3 tool by the course's own rule)
  - [ ] Glossary: add MCP terms (rug pull, shadowing, confused deputy, surface pinning),
        voice (WER/CER, latency budget, barge-in), judging (position bias, pairwise-vs-
        absolute, self-consistency), memory strategies
  - [ ] Fix cross-refs: McNemar is M5 not M9; P2 M9 "move to capstone" precedes M10–11

## Wave 3 — The rigor thread (what makes graduates defensible)

- [ ] 3.1 Power & variance — ship as *provided tools learners interpret*, not derive
  - [ ] P2 M5: Wilson CI + bootstrap demo where "always report a CI" is first stated
  - [ ] MDE calculator ("at N=24 paired you can only detect X pp")
  - [ ] P3 new M7.5: flaky-gate simulation lab (run 5-case smoke 20×, plot false-fail
        rate per FAIL_DELTA) — very QA-native; turns a hand-wave into a measurement
  - [ ] P3 `gate.py`: wire McNemar in. Module promises "a threshold + significance test
        decides" (:114) but ships a bare threshold (:1174).
  - [ ] P5: per-task pass^k instead of averaging seeds away; hierarchical (task→seed)
        bootstrap for the paired CI; state MDE in the eval card — the honest answer to
        "900 runs" really being ~50 paired tasks
- [ ] 3.2 Hold-out confirmation discipline (P2 M8's patch-and-rerun loop is textbook
      p-hacking, currently uncorrected). Final headline = one pre-declared test on hold-out.
- [ ] 3.3 One judge standard: κ on ≥50 labels + CI. P3 M11 uses κ on 40–100; P5 M5
      regresses to Spearman on n=20 with no acknowledgement. Add base-rate-trap warning
      to P2 M4 cross-linking P2 M10.

## Wave 4 — New content closing real 2026 gaps

- [ ] 4.1 **Test the controls, not just the attacks** (deepest content gap; most
      QA-native thing in the course)
  - [ ] Egress-allowlist/sandbox lab — exfil ASR → 0 via structural control without
        touching the model
  - [ ] HITL approval-gate lab — trigger correctness + the truncated-payload failure
        the course already narrates (Cursor) but never tests
  - [ ] Output sanitization / spotlighting; least-privilege as a testable property
  - [ ] Reframe P6 M3/M4 as "direct injection basics", forward-ref M9 (indirect)
- [ ] 4.2 Ship interview-prep for real — 6 promised sub-files don't exist; security +
      governance (the differentiating material) gets 4 of 18 questions; voice gets 0
- [ ] 4.3 P4 M9 multi-turn — complete `run_conversation`, per-step scoring, one PTY
      example (currently a `...` stub under a "real agents are multi-turn" headline)
- [ ] 4.4 Browser/computer-use agent testing — as an **addon** (matches existing addon
      pattern), not a new P7 module. Plus streaming partial-tool-call parsing lab.
- [ ] 4.5 CI cost guardrails for unattended agents (P1 M7 box + P3 M9 tie-in)
- [ ] 4.6 Tool-call args capture & redaction (P4 M5) — args carry secrets/paths
- [ ] 4.7 Portal: `fmtHours` dead ternary; `smoke.mjs` hardcoded Chrome path →
      `CHROME_PATH`; empty-downloads UI hint; onboarding deep-link return-to-route
- [ ] 4.8 Windows/PowerShell hook variants for P1 labs

## Explicitly rejected

- Fine-tuning/training phase — out of scope for a QA audience
- Python → TypeScript — ecosystem is Python-first; churn without value
- More benchmark-*running* content — the course correctly builds toward *authoring*
- Portal rewrite / backend — localStorage is right for this audience
- Shared cross-phase constants module — would couple the standalone starter zips
