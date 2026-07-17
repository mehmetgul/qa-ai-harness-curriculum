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

## Wave 0 — DISCOVERED DURING EXECUTION (not in the original review)

- [x] 0.1 **The portal was broken for every Windows learner on a fresh clone.**
      `core.autocrlf=true` + no `.gitattributes` → markdown checks out as CRLF →
      the parser's line-anchored regexes match nothing → phases render with zero
      modules, zero labs, no capstone — and the build exits 0. The author's own copy
      worked only because git had not yet rewritten those files. This shipped in the
      initial commit and no reviewer caught it; it surfaced only when a migration
      script reproduced the same corruption locally.
      Fixed: `.gitattributes` (`* text=auto eol=lf`) + a build guard. Verified by
      deliberately re-corrupting a phase (build exits 1) and by cloning fresh with
      `autocrlf=true` (LF preserved, all checks pass).
- [x] 0.2 Two further SyntaxErrors found by `check_code_blocks.py` on its first run —
      both missed by all four deep reviewers. Marked as explicit sketches.
- [x] 0.3 `rtk` identified: it is the author's **personal** shell wrapper from their own
      global config, leaked into learner labs in P1/P2/P8. Replaced with `git`/`jq`/
      `less`; added a guard so personal tooling can't leak again.

## Wave 1 — Credibility fixes (mechanical, do first)

- [x] 1.1 Fix verified code bugs — DONE
  - [x] `debate()` non-default-after-default SyntaxError + undefined `call_llm`
        (phase-07-build-to-test.md:1104, :1108, :1113, :1121 — uses `call_llm`,
        file defines `call_claude` at :269)
  - [x] `JUDGE_MODEL` assigned but never used; comment claimed `gpt-4o` is a
        "different family from gpt-4o-mini" — same family, contradicting the
        self-preference lesson the module teaches. Judge is now Anthropic vs an
        OpenAI SUT, uses the variable, and prints provenance with every verdict.
  - [x] P2 M7 `run.py` — argparse added (+ the `argparse` import it lacked); arms
        validated against arms.yaml so a typo can't silently run 2 arms as 3.
        Advertised command also used a malformed `claude-3-haiku`. Marked the
        example numbers as illustrative-not-measured.
  - [x] P3 `snapshot_match` — missing golden returned **pass**, so an unblessed canary
        was green forever. Now NOANSWER (+ `NOANSWER` import, `EMBEDDING_MODEL` pinned
        and stored in each golden record so a silent embedder upgrade can't drift it).
  - [x] P5 p95 — reviewer was partly wrong: `[18]` IS p95 and no IndexError reproduced.
        The real bugs: the `<20` fallback returned `max()` (p100), and reporting used a
        *second, disagreeing* formula. Empirically both reported **100.0 as p95** on a
        10-sample outlier set where the true value is 55.5. One shared `p95()` now.
  - [x] **DISCOVERED**: `python -m phase-2.sql_eval.gate` (5 sites) was doubly broken —
        wrong phase number AND hyphens are illegal in Python module names, so it could
        never have run. Plus 3 quoted `"phase-1"` path segments the slash-anchored
        migration regex never saw. Linter extended to catch both classes.
  - [x] Phantom `rtk` tool: 7 occurrences across P1 M9, P2 M11, P8 M9 → plain git/jq/less
  - [x] P6 malformed tables — 3 rows fixed (M4 :593, M6 :860 had a phantom 3rd "Fix"
        column whose advice silently vanished from the render; M4 :484 had an
        unescaped `|` inside `curl | bash` splitting the cell). Found by writing
        `scripts/check_tables.py`, now in CI — markdown drops overflow cells silently,
        so this class of bug is invisible by construction.
  - [x] "five things"/six-row — **CLAIM REJECTED.** The reviewer miscounted. The table
        has 6 rows but row 1 ("New PR broke a metric") is the ✅/✅ contrast row showing
        what CI *does* catch. Exactly 5 rows are monitoring-only. The heading is right.
  - [x] "Phase 4 or 4" typo — **DOES NOT REPRODUCE.** No such string in any phase file.
  - [x] `orchestration.py` attempts loop-variable leak → bound explicitly;
        `end_state.py` KeyError → three-state verdict (`passed=None` = "not scored").
        Found a second layer: `bool(end["passed"])` coerced None→False, relabelling
        "never scored" as "agent got it wrong". Starter's copy fixed too (it's a DONE
        layer students inherit). 2 regression tests, verified failing against old code.
  - [x] P8 employer list — **restructured, not merely refreshed**. A fresher snapshot
        rots in 6 months; the critique's point was to build durable mechanisms. Now
        organised by the 5 hiring buckets (what each interviews you on, mapped to the
        artifact that answers it) + a 10-minute "refresh recipe" that generates a
        current list from self-refreshing sources (contributor graphs, paper
        affiliations, title searches). The old list's own rot is used as the cautionary
        example. Dated 2026-07 with an explicit "don't trust this, including this page".
  - [x] Stale URLs: `inspect.ai-safety-institute.org.uk` → `inspect.aisi.org.uk`
        (old domain, inconsistent with the 5 other refs); `OpenDevin/OpenDevin` →
        `All-Hands-AI/OpenHands` (4 sites — repo renamed).
- [x] 1.2 **DONE** — phase-renumber off-by-one. Reviewers found 3 files; it was 6.
      Every phase from 2 onward wrote one directory back (P2→phase-1/, P3→phase-2/,
      P4→phase-3/, P5→phase-4/, P6→phase-5/, P7→phase-6/). Phase 0 was correct because
      it precedes the insertion point. 140 paths via `scripts/fix_lab_paths.py`
      (reviewed script, not hand edits: replacement order is load-bearing — phase-03
      holds both its own `phase-2/` and the prior phase's `phase-1/`, so an ascending
      pass double-shifts; the dry run caught exactly that bug in my first draft).
      The newer bolted-on modules (`phase3/`, `phase4/`) already had the correct
      number and were only re-spelled, never shifted.
- [x] 1.3 **DONE (partial by design — the partiality IS the honesty).**
  - [x] `models.json` registry + `scripts/check_models.py` (fails on deprecated, warns
        on pending) + `scripts/fix_model_ids.py` (dry-run first; `newline=""` so it
        can't repeat the CRLF disaster).
  - [x] **All 25 Anthropic stale IDs migrated** — `claude-3-5-*` → `claude-sonnet-5` /
        `claude-haiku-4-5`, incl. `-latest` floating aliases (an eval pointed at a
        moving target silently redefines its own baseline) and a malformed
        `claude-3-haiku`. Zero deprecated IDs remain; CI enforces it.
  - [x] **87 `gpt-4o-mini` + 12 `gpt-4o` deliberately NOT migrated.** The current OpenAI
        ID could not be verified against live docs, and inventing a plausible-looking
        model ID is precisely the failure this curriculum teaches against — a wrong ID
        looks exactly like a right one until someone spends money. They sit in
        `models.json → pending_verification`, reported loudly by CI every run, with a
        10-minute resolution recipe. **Author action: one pass on the live OpenAI docs,
        add pairs to fix_model_ids.py, flip CI to `--strict`.**
  - [x] P5 pricing: the migration incidentally fixed the missing-current-model half. The
        silent `$0.00` fallthrough now emits a `RuntimeWarning` naming the model and
        saying cost_per_correct is meaningless — with a regression test verified to fail
        against the old code. Starter's TODO reworded: it used to *teach* the silent
        zero ("an unknown model should cost 0.0, not crash").
  - [x] Prices flagged `UNVERIFIED PLACEHOLDER` + `PRICING_VERIFIED_ON` in both starter
        and reference — the migration renamed keys but carried 2024 prices onto them,
        which is exactly the kind of quiet wrongness the course warns about.
- [x] 1.4 **The curriculum tests itself** (durable mechanism — critique's best idea)
  - [x] `scripts/check_code_blocks.py` — compile-checks every Python block. 132/134
        parse; the 2 skips are explicitly marked sketches. Found 2 real SyntaxErrors
        on its first run that four deep reviewers had missed.
  - [x] `scripts/check_reproducibility.py` — no author-only paths or personal tooling.
        341 files scanned. Encoding-safe (a cp1252 console crash would have made CI
        fail on the author's own machine).
  - [x] Portal `validate()` — build fails loudly if any phase parses to 0 modules/labs
        or loses its hour total. Proven by deliberate corruption → exit 1.
  - [x] `scripts/check_lab_paths.py` — enforces "a phase writes to its own directory";
        allows backward refs, rejects forward ones. Verified against the real bug by
        reverting Phase 6 to broken (7 hits, exit 1). 155 refs currently clean.
  - [x] `.github/workflows/curriculum-checks.yml` — all four checks + portal build +
        an explicit CRLF assertion. Whole suite verified green locally.
  - [x] `scripts/check_models.py` wired into CI — fails on deprecated, warns on pending.

## Wave 2 — Structural reconciliation (the real work)

- [x] 2.1 **DONE — substrate fixed, and the diagnosis was confirmed by the repo itself.**
      The curriculum contained BOTH products: phase-01:2078 installs the *agentic*
      `@github/copilot`, while phase-04 targeted the *old one-shot* `gh copilot suggest`
      extension. The reviewers' "the schema is fictional" theory was wrong — the real bug
      was mixing two products with the same name. Fixed: a comparison table naming both
      explicitly, prereqs pointing at the agentic one, and the session-schema deep-dive
      reframed as "verify against YOUR install; if it disagrees, the product is right and
      this page is wrong" (it's an undocumented internal store, and this ties into M11's
      OTel punchline about vendor parsers being the By.XPATH of agent testing).
      Added **LAB 1.0** — does it loop / is there a trajectory / does injection take
      (BANANA test, both directions, so a leftover file can't contaminate the control).
      Made it a *tracked* lab in Module 1, not preamble prose — a gate you can't tick is
      a gate you skip. P4: 20→21 labs, 321→322 tasks. Verified rendering in the portal.
- [x] 2.2 **DONE — caveman defined once.** Worse than reported: Phase 0 contradicted
      *itself* (:119 output-verbosity vs :1408 "the prompt you compressed"). Settled by
      argument, not preference: caveman is an instruction file loaded INTO the context,
      so it is physically incapable of compressing input before the model reads it — it
      *is* part of that input. Output-verbosity is the only coherent reading.
      Authoritative definition box added at first mention (P0 M1) covering what it
      changes, what it does not, the claim, the risk, and the measured variable. Fixed
      P0:1408, P4:2070, P3:1813 (which had caveman "dropping retrieved chunks" — now
      reframed as the *third* RAG culprit: correct reasoning, lossy delivery, which is
      the genuinely interesting failure the triad exposes).
- [x] 2.4 **DISCOVERED 2026-07-16 — Phase 2 M1/M3 are non-runnable for everyone.**
      Six references across P2/P4/P5 send learners to
      `~/IdeaProjects/other-projects/caveman-main/evals/` and assert "you have it
      locally". Nobody has it — verified it does not exist on the author's own machine
      either. P2 Module 3's entire credible-eval walkthrough is built on this phantom
      folder. It also violates bootcamp principle #2 (reproducibility).
      Fix: ship `examples/three-arm-eval/` — self-contained, keyless, no-deps, honestly
      labelled as an authored teaching example (NOT caveman's real evals). Repoint the
      six references. Cannot use inspect_evals here: P2 forbids Inspect until P3.
- [x] 2.3 **DONE — bolted-on layer integrated.**
  - [x] P6 capstone rubric re-cut: security/governance now **25 of 100** (agent security
        12, MCP security 8, governance 5), M12 voice as +5 bonus (it's an optional
        specialization per the phase intro). Artifact tree extended to match — a rubric
        grading files the tree never mentions is a trap. The completion checklist
        already demanded M9–12; rubric and checklist finally agree.
  - [x] P6 instructor pacing → 4 weeks / 12 modules (header + README already said 4wk;
        only the notes were stuck at the old 3wk/8-module shape, hiding 13h).
  - [x] **DISCOVERED**: M9/M10 capstone tie-ins were built on caveman-as-middleware
        ("sits between tool output and the agent's reasoning"). Impossible for an
        instruction file. Rewrote to the real mechanism — and it yields a *better*
        lesson: caveman can't strip an injected payload (it's not in that data path),
        but terseness may leave ASR flat while collapsing whether the agent *narrates*
        the attack. Same exfil, quieter transcript → observability loss masquerading as
        a security win. Lands M9's own thesis (score the action sequence, not the text)
        on the learner's own capstone.
  - [x] P2 capstone identity: committed to text-to-SQL. M10's Lab 10.1 demanded
        "caveman vs Copilot" runs the learner never produced (that's Phase 5). Rewrote
        M10/M11 hooks, labs, and quality-model to use the learner's own three-arm data,
        with an explicit forward-ref to Phase 5 rather than a false back-ref.
        Also: instructor notes still cited the deleted caveman-evals demo → now
        `examples/three-arm-eval/`; "PR to caveman" → a real OSS project (caveman isn't
        public).
  - [x] P0 M10 Inspect AI lab → raw SDK. P0 called Inspect "your daily driver" while P2
        (two phases later) says "don't install yet — Phase 3". Rewrote with the SDK the
        module's own DEMO uses, and turned the constraint into the lesson (principle #6,
        *no magic*: feel the loop before adopting the framework). Also killed a
        `-latest` alias — models.json bans floating aliases in evals.
  - [x] Glossary: +13 P6 terms (rug pull, shadowing, confused deputy, surface pinning,
        exfil channel, eval SLO, direct-vs-indirect) with voice in its own skippable
        block; +7 P7 terms (position bias, self-preference, pairwise-vs-absolute,
        self-consistency, κ calibration, memory strategies).
  - [x] Cross-refs: McNemar M9→M5 (M9 is the report module); P2 M9's "Move to capstone"
        → "Move to Module 10" with a reason why 10–11 must precede the report.

## Wave 3 — The rigor thread (what makes graduates defensible)

- [x] 3.1 Power & variance — shipped as runnable tools learners interpret.
  - [x] P2 M5: `error_bars.py` DEMO — Wilson CI, paired bootstrap, and MDE, all stdlib,
        all verified by running the block. Lands the Module 3 cliffhanger: at N=24 the
        MDE is 26-37pp, so the 2-arm blog post couldn't have measured its own claim.
        Includes a self-deprecating authoring note: TWO confident wrong MDE numbers in
        the draft, both corrected by running the code — the method, demonstrated.
  - [x] MDE calculator with a `rho` (arm-correlation) parameter so learners report the
        honest worst-case, not an optimistic paired number.
  - [x] P3 M7: `gate_sim.py` DEMO + LAB 7.2b — simulate false-alarm vs miss rate per
        FAIL_DELTA. The verified output is a *stronger* lesson than planned: at N=24 NO
        threshold is clean (even -15% fires 5.4%), N=100 gets there at -8%. Teaches that
        the threshold knob can't fix an underpowered suite — design has to change.
  - [x] P3 `gate.py`: McNemar wired in (pulled forward from Wave 3 — it was the same
        defect as a Wave 1 item). Deeper than reported: the baseline stored only a
        **rate**, but a paired test needs per-case outcomes — so the snapshot format
        had to change (`sample_results()`). The gate now fails only when the drop is
        large AND the paired test agrees; a large-but-insignificant drop warns as
        "underpowered — NOT evidence of safety", which is the honest reading at
        smoke-test N. Added a plain-English note on what the gate cannot see.
  - [x] P5: per-task pass^k instead of averaging seeds away; hierarchical (task→seed)
        bootstrap for the paired CI; state MDE in the eval card — the honest answer to
        "900 runs" really being ~50 paired tasks
  - [x] **DONE** — P5 M6 deep-dive rewritten: "average across seeds" → carry THREE views
        (per-task pass^k reliability, paired McNemar on majority-pass, task-level
        bootstrap CI that respects the seed nesting). Reporting-layer comment fixed to
        say "majority-pass, report pass^k separately". Exemplar TL;DR now states MDE
        (~9pp) and κ-with-CI instead of the old bare Spearman.
- [x] 3.3 **DONE** — one judge standard. P2 M4 gets a base-rate-trap warning box
      (all-pass judge scores 80% agreement, catches zero failures) cross-linking M10's
      TPR/TNR + κ. P5 M5 raised from Spearman-on-20 to κ≥0.6-with-CI on 50 labels,
      grade-then-run to avoid anchoring, iteration count disclosed. All 6 downstream
      Spearman references (checkpoint, rubric, exemplar, quiz, reviewer-Q, checklist)
      updated to match.
- [x] 3.2 **DONE** — hold-out confirmation. P2 M8 deep-dive names the patch-and-rerun
      loop as p-hacking that "feels like engineering", with a 4-step pre-registered
      confirmation ritual on the sequestered hold-out and the two honest disclosures it
      earns (iteration count + working-set and hold-out numbers side by side).
      (3.3 judge-standard reconciliation done above, folded under 3.1.)

## Wave 4 — New content closing real 2026 gaps

- [x] 4.1 **DONE — test the controls, not just the attacks.** P6 M9 gains the
      prompt-level-vs-structural distinction + two tracked labs: egress allowlist
      (exfil ASR→0 without touching the model, with the utility check) and HITL gate
      (trigger correctness + the Cursor full-payload-truncation test). Rubric re-cut:
      new 6-pt "Security controls tested" row, security/governance cluster now 27pts.
      M3/M4 reframed as direct-injection basics forward-ref'ing M9. P6 14→16 labs.
- [x] 4.2 **DONE** — all six interview-prep files shipped (were broken links). 04
      security/governance is the heaviest with 8 deep questions; the mock script drills
      the "ASR is 34%, now test the control" pivot. README reframed to a real index.
- [x] 4.3 **DONE** — P4 M9 multi-turn. Complete `run_conversation` (single-turn loop
      wrapped over a shared messages list = the conversation memory), full per-step
      scorer with all-or-nothing conversation verdict + `first_failure`. PTY path
      described as the same outer loop with a different send/read primitive.
- [x] 4.4 **DONE** — browser/computer-use addon (`addon-browser-agent`, starter+ref,
      6 tests, keyless MockBrowserAgent). Headline scorer `selector_validity` catches
      hallucinated UI; also stuck-loop + efficiency. **Caught my own reproducibility
      bug**: used Python `hash()` (per-process salted) → switched to hashlib so the
      aggregate is stable run-to-run (the course's own principle #2). Registered in
      zip-build + Addons page (now 5 add-ons). Plus P7 M2 streaming partial-tool-call
      lab: a `ToolCallAccumulator` that never surfaces a truncated `rm -rf /tm` —
      verified char-by-char, back-to-back calls, and braces-inside-strings.
- [x] 4.5 **DONE** — CI cost guardrails (P1 M7): --max-turns / truncate+skip oversized
      diffs, per-run cost ceiling that fails the job, account cap. Tied to P5 run_grid.
- [x] 4.6 **DONE** — tool-arg redaction (P4 M5): a 4th trace-shape decision; recursive
      redactor (sk-/AKIA/ghp_/private-key/generic) run at capture time, verified.
- [x] 4.7 **DONE (mostly)** — `fmtHours` dead ternary fixed; `smoke.mjs` → CHROME_PATH
      with cross-OS probing; empty-downloads now shows a "run npm run zips" hint.
      Deep-link return: **CLAIM REJECTED** — empirically tested (cleared profile,
      deep-linked /phase/3, completed onboarding → landed on Phase 3, not /). Onboarding
      doesn't navigate; the URL survives. No fix added to working behavior.
- [x] 4.8 **DONE** — Windows/PowerShell hook variants for P1 M6. Full `format.ps1` +
      `test-gate.ps1` with the identical exit-code contract (2 blocks, stderr surfaced),
      the settings.json PowerShell handler, and two real gotchas (native-exe `2>&1`
      flipping `$LASTEXITCODE`; no chmod but execution-policy friction). Logic verified
      in PowerShell 5.1.

## Explicitly rejected

- Fine-tuning/training phase — out of scope for a QA audience
- Python → TypeScript — ecosystem is Python-first; churn without value
- More benchmark-*running* content — the course correctly builds toward *authoring*
- Portal rewrite / backend — localStorage is right for this audience
- Shared cross-phase constants module — would couple the standalone starter zips
