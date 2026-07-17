# 🎤 interview-prep/

Question banks and drills for landing an **AI QA / Eval / Agent-Harness Engineer** role.
Pairs with **Phase 8 → Module 6 (Interview Prep)**. Every question here is answerable from
something you *built* in this bootcamp — the goal is to connect each answer to an artifact in
your portfolio, not to recite theory.

> **How to use:** Don't memorize answers. For each question, (1) answer out loud in ≤90 s,
> (2) name the **artifact** from your repo that proves it, (3) note the one follow-up an
> interviewer would ask next. If you can't point to an artifact, that's a gap to close before
> you apply.

## Files

This README is the master bank for a quick pass. Each themed file below goes deeper —
model answers, the follow-up an interviewer asks next, and the trap questions that are
really testing your honesty. Do the **[mock-interview-script](mock-interview-script.md)**
as a timed dry run once you've been through the themes.

```
interview-prep/
├── README.md                    ← you are here (the master question bank)
├── 01-fundamentals.md           ← tokens, sampling, determinism, reasoning models
├── 02-eval-design.md            ← three-arm design, judges, κ, clustering, MDE, hold-out
├── 03-harness-architecture.md   ← driver/capture, trajectory scoring, OTel, the 6 layers
├── 04-security-governance.md    ← direct vs indirect injection, ASR, controls, MCP, voice, ISO/NIST
├── 05-behavioral.md             ← the null-result story, error-analysis-first, STAR-Q
└── mock-interview-script.md     ← a timed 45-min self-run mock
```

> **Where the interview is won:** [04-security-governance](04-security-governance.md).
> Almost no self-taught candidate can go three questions deep on indirect injection,
> testing structural controls, or MCP poisoning — and it's exactly what a 2026 team
> probes. That file has the depth; the mock script drills the pivot that reads as senior.

---

## Core question bank (start here)

### 1. Fundamentals
1. What is a token, and why does it matter for *cost* and *latency* testing? *(Artifact: Phase 0 provider-comparison CLI.)*
2. Same prompt, `temperature=0`, two different outputs — how is that possible, and how do you test a non-deterministic system? *(Artifact: determinism lab.)*
3. How does evaluating a **reasoning model** differ from a standard model? Why don't you score the visible thinking trace? *(Artifact: Phase 4 reasoning-trace scorer.)*

### 2. Eval design
4. Walk me through a **three-arm eval**. Why three arms and not two? *(Artifact: Phase 2 eval dataset.)*
5. You used an LLM as a judge. How do you know the judge is any good? *(Answer: agreement-with-human as a first-class metric, position-swap + cross-family controls, versioned judge. Artifact: Phase 3 compound judge.)*
6. Your A/B pass-rate delta is +4%. Is it real? *(Answer: clustered/paired standard errors, not naive; cases cluster by task/repo. Artifact: Phase 2 statistical-validity lab.)*
7. How do you evaluate a **RAG** feature, and how do you tell a retrieval failure from a generation failure? *(Answer: the RAG triad + precision@k. Artifact: Phase 3 RAG lab.)*

### 3. Harness architecture
8. Why separate the **driver** from the **capture** layer? *(Artifact: Phase 4 AgentDriver library.)*
9. What's the difference between **end-state** scoring and **trajectory** scoring, and when do you need both? *(Artifact: Phase 5 harness.)*
10. Your capture parses a vendor's private SQLite schema. The vendor changes it — what's your portable fallback? *(Answer: OpenTelemetry GenAI spans. Artifact: Phase 4 OTel lab.)*
11. Walk me through your end-to-end harness. What did you actually measure, and what's the honest confidence interval? *(Artifact: Phase 5 capstone — the caveman-vs-Copilot-CLI report.)*

### 4. Security & governance
12. What is **indirect prompt injection**, and why do agents make it dangerous in a way chatbots don't? *(Artifact: Phase 6 agent-security suite.)*
13. Define **attack-success-rate** and **task-utility-under-attack** — why must you report both? *(Artifact: ASR scorer.)*
14. What is **MCP tool poisoning**, and how would you test an MCP server for it? *(Artifact: Phase 6 MCP-security PoC; MCPTox / NSA MCP CSI as references.)*
15. As an architect, how do you justify your eval *scope* to leadership or an auditor? *(Answer: map criteria to ISO/IEC 25010 + NIST AI 600-1; ship a quality-bar/SLO policy. Artifact: Phase 5 eval card + Phase 6 governance module.)*

### 5. Behavioral / project walkthrough
16. Tell me about a real failure your harness caught that a human review would have missed.
17. Show me a result you reported that was *less* impressive than the demo suggested — how did you handle it? *(Tests the "honest measurement" principle.)*
18. You're 2 weeks into the role and asked to "set up evals." What do you do in week 1? *(Answer: error-analysis-first — hand-label traces before building any judge.)*

---

## The "artifact map" (fill this in)

| Interview theme | Your artifact (URL) |
|---|---|
| I can call any LLM API | _(Phase 0 CLI)_ |
| I'm a power-user of agentic tooling | _(Phase 1 toolkit)_ |
| I design honest evals | _(Phase 2 dataset)_ |
| I ship eval pipelines | _(Phase 3 CI suite)_ |
| I drive & capture any agent | _(Phase 4 driver lib)_ |
| I ran a real benchmark end-to-end | _(Phase 5 report)_ |
| I think about production failure modes | _(Phase 6 drift + security)_ |
| I understand agents from the inside | _(Phase 7 mini-agent)_ |

> When every row has a public URL, you're ready to apply.
