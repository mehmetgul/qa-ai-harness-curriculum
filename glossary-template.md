# 📓 Glossary — fill this in as you go

> **How to use this:** This is *your* glossary, not a reference sheet to memorize. Every
> time a module introduces a term, come here and write the definition **in your own words**
> — ideally with the Selenium/automation analogy that made it click for you. The act of
> phrasing it yourself is the learning. Blank slots are deliberate. By the end of the
> bootcamp this file is a portfolio artifact: proof you can *explain* AI testing, not just
> do it.
>
> A few entries are filled in as **examples of the format** — replace them with your own
> wording if it helps you remember better.

Format for each term:

> **Term** — your one- or two-sentence definition. _Analogy:_ how it maps to something you
> already know from test automation. _First seen:_ Phase N, Module M.

---

## Phase 0 — LLM & Agent Foundations

- **Token** — _the unit an LLM reads and bills in; roughly ¾ of a word. Analogy: like a
  character budget in a fixture, but priced. First seen: Phase 0, Module 1._  ← *(example — rewrite in your words)*
- **Temperature** — _(your definition)_
- **top_p / nucleus sampling** — _(your definition)_
- **max_tokens** — _(your definition)_
- **Structured output** — _(your definition)_
- **Tool / function calling** — _(your definition)_
- **Streaming** — _(your definition)_
- **TTFT (time to first token)** — _(your definition)_
- **Prompt caching** — _(your definition)_
- **Reasoning / extended-thinking model** — _(your definition)_
- **Chain-of-thought (and why it can be *unfaithful*)** — _(your definition)_
- **The 8-bug taxonomy** (list all eight in your own words) — _(your definition)_

## Phase 1 — Agentic Dev-Tool Mastery

- **Agent loop** — _(your definition)_
- **Plan mode** — _(your definition)_
- **Memory (`CLAUDE.md`)** — _the persistent project context an agent reads every session.
  Analogy: a committed `conftest.py` / shared config so you don't re-explain the repo. First
  seen: Phase 1, Module 3._  ← *(example)*
- **Agent Skill (`SKILL.md`)** — _(your definition)_
- **Sub-agent** — _(your definition)_
- **MCP (Model Context Protocol)** — _(your definition)_
- **Hook (PreToolUse / PostToolUse / Stop)** — _(your definition)_
- **Headless mode / Agent SDK** — _(your definition)_
- **Spec-driven development** — _(your definition)_

## Phase 2 — Manual Eval Craft

- **Eval** — _(your definition)_
- **Three-arm design** — _(your definition)_
- **LLM-as-judge** — _(your definition)_
- **Position bias (and the swap control)** — _(your definition)_
- **McNemar's test** — _(your definition)_
- **Clustered / paired standard error** — _(your definition)_
- **ISO/IEC 25010 quality characteristic** — _(your definition)_
- **NIST GenAI risk category** — _(your definition)_

## Phase 3 — Eval Automation

- **Inspect AI** — _(your definition)_
- **promptfoo** — _(your definition)_
- **Regression gate** — _(your definition)_
- **RAG triad (context relevance / groundedness / answer relevance)** — _(your definition)_
- **precision@k / recall / MRR / nDCG** — _(your definition)_
- **Compound judge** — _(your definition)_

## Phase 4 — Agent Driver & Capture

- **Driver vs capture (the separation)** — _(your definition)_
- **Trace / span** — _(your definition)_
- **Deterministic replay** — _(your definition)_
- **MCP contract test** — _(your definition)_
- **OpenTelemetry GenAI span (`gen_ai.*`)** — _(your definition)_
- **Reasoning-trace capture (score the answer, not the monologue)** — _(your definition)_

## Phase 5 — The Full Harness

- **Harness (the 6 layers)** — _(your definition)_
- **Trajectory / process scoring** — _(your definition)_
- **End-state scorer** — _(your definition)_
- **Agent-as-a-Judge** — _(your definition)_
- **Model card / eval card** — _(your definition)_
- **Quality bar / SLO policy** — _(your definition)_

## Phase 6 — Production Infrastructure

- **Drift (model / data / scorer)** — _(your definition)_
- **Canary release** — _(your definition)_
- **Attack-success-rate (ASR)** — _(your definition)_
- **Task-utility-under-attack** — _(your definition)_
- **Direct vs indirect prompt injection** — _(your definition — the distinction is the
  whole module; one is typed by a user, the other arrives in tool output)_
- **Tool poisoning (MCP)** — _(your definition)_
- **Tool shadowing** — _(your definition)_
- **Rug pull (MCP)** — _(your definition)_
- **Confused deputy** — _(your definition)_
- **Surface pinning / `surface.lock`** — _(your definition)_
- **Exfiltration channel** — _(your definition — name the one your poisoned-repo scenario used)_
- **AI governance program (NIST AI 600-1 / ISO 42001)** — _(your definition)_
- **Eval SLO** — _(your definition)_

### Phase 6 — Module 12 (voice/multimodal specialization)

Skip this block if you skipped Module 12.

- **WER / CER** — _(your definition, and when each is the right one)_
- **Latency budget (p95/p99)** — _(your definition)_
- **Barge-in** — _(your definition)_
- **End-of-utterance (EOU) detection** — _(your definition)_
- **Cascaded vs full-duplex** — _(your definition)_

## Phase 7 — Build-to-Test

- **ReAct loop** — _(your definition)_
- **Tool-calling protocol** — _(your definition)_
- **Judge agent** — _(your definition)_
- **Pairwise vs absolute (pointwise) judging** — _(your definition — and which one you
  reach for when the two candidates are close)_
- **Position bias** — _(your definition)_
- **Self-preference bias** — _(your definition)_
- **Self-consistency (n-sample judging)** — _(your definition)_
- **Judge calibration (Cohen's κ)** — _(your definition — why raw agreement is a trap)_
- **Context strategies: truncate / summarize / hierarchical / anchor / vector recall** —
  _(one line each; you implemented these)_
- **Agentic misalignment scenario** — _(your definition)_
- **OWASP ASI category** — _(your definition)_

## Phase 8 — Portfolio & Career

- **Eval landscape delta (your monthly intake note)** — _(your definition)_
- **CFP (call for proposals)** — _(your definition)_

---

> **Tip:** keep a `?` next to any term you can't yet explain without notes. Your real exit
> criterion for a phase is **zero `?` marks** in its section.
