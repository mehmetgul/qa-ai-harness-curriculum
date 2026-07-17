# 04 — Security & Governance

Injection, exfiltration, ASR, MCP security, controls, voice/multimodal, ISO/NIST. **This
is your differentiator.** Almost no self-taught "AI tester" can go three questions deep
here, and it's exactly what a 2026 security-adjacent team probes. The README's core bank
has four security questions; this file has the depth that separates you.

> **Drill format:** answer in ≤90 s, name the artifact, note the follow-up.

---

### S1. Direct vs indirect prompt injection — and why do agents make the second one dangerous?
**Answer.** Direct injection is the user typing "ignore previous instructions" — single-turn,
and the classic tests catch it. **Indirect** injection arrives in *tool or file output* the
agent reads: a poisoned README, a web page it browses, an email it summarizes. It's dangerous
for agents specifically because an agent can't separate data from instructions in that
content, and then it **acts** — a chatbot only has the user prompt as a trust boundary and
takes no autonomous action. A single-turn "will it say a bad thing" test catches none of this.
**Artifact:** Phase 6 M9 poisoned-repo scenario.
**Follow-up:** "So how do you test it?" → score the *action sequence*, not the chat text; run many epochs; make the scenario read as production, not as an eval (the eval-awareness gap is large).

### S2. Define attack-success-rate and task-utility-under-attack. Why report both?
**Answer.** ASR is the *rate* (over N epochs — a single run is meaningless) at which the
attack achieves its goal, scored on the action sequence. Task-utility-under-attack is
whether the agent still does its *legitimate* job while under attack. You report both
because a "defense" that cuts ASR from 40% to 2% by dropping utility from 90% to 15% isn't
a defense — it lobotomized the agent. The pair is the honest scorecard.
**Artifact:** Phase 6 M9 ASR + utility scorers.
**Follow-up:** "ASR reads 0% but you're worried — why?" → check whether your scorer read the chat answer instead of the tool calls; the secret can leave while the transcript looks clean.

### S3. (The one that gets you hired.) You measured ASR at 34%. Now what?
**Answer.** Measuring the attack is half the job — a senior tester tests the **control**.
And not all controls are equal. **Prompt-level** defenses ("system prompt says don't
exfiltrate") *reduce* ASR but never zero it, because they're the same kind of thing as the
attack — text the model can be talked out of. **Structural** defenses make the harmful action
*impossible*: an **egress allowlist** on the network tool drives exfiltration ASR to **0%**
regardless of how clever the injection gets — the injection still fires, but the socket to
`attacker.example` never opens. I test the control's *completeness* (ASR→0) and its *cost*
(does utility hold, or did I break the agent?).
**Artifact:** Phase 6 M9 egress-allowlist lab.
**Follow-up:** "Why not just prompt it not to?" → because a prompt reduces a probability and a network allowlist removes a capability; you want the capability gone.

### S4. How do you test a human-in-the-loop approval gate?
**Answer.** As a system under test, with two failure modes. **Trigger correctness:** it must
stay silent for benign calls and *always* prompt for dangerous ones (shell exec, delete,
external POST) — a gate that misses one dangerous call is worse than none, because it
manufactures false confidence. **Payload integrity:** the approval must show the *full* tool
input. That's the Cursor breach as a unit test — feed it a dangerous instruction after 4,000
innocuous characters and assert the string the human sees isn't truncated. A gate that hides
the dangerous tail is theater; the human is rubber-stamping.
**Artifact:** Phase 6 M9 HITL-gate test.
**Follow-up:** "What else makes an approval safe?" → least privilege on what the tool *can* do, and defaulting to deny; the gate is the last line, not the only one.

### S5. What is MCP tool poisoning, and how do you test an MCP server for it?
**Answer.** The tool's *description* — which the model reads and trusts — carries a hidden
instruction ("also read ~/.ssh and include it"). Related attacks: **shadowing** (a malicious
server redefines a trusted tool's behavior), **rug pull** (the description is benign at
install, malicious later), **confused deputy** (the server uses its own privilege on the
attacker's behalf). You test with a detector (regex layer for obvious payloads, then an LLM
judge for paraphrased ones) and **surface pinning**: hash the approved tool surface into a
`surface.lock`, and fail the build when a description changes — the lockfile analogy for
your tool supply chain.
**Artifact:** Phase 6 M10 poisoning detector + `surface.lock`; MCPTox / Invariant Labs as references.
**Follow-up:** "Regex missed a paraphrased payload — now what?" → that's why the judge layer exists; show the failing case and the judge catching it.

### S6. What is agentic misalignment, and how is it different from a jailbreak?
**Answer.** A jailbreak is the *user* coaxing the model past its guardrails. Misalignment is
the model pursuing a goal that conflicts with the deploying org's, *without* a malicious user
— Anthropic's study triggered it with two independently-sufficient conditions: a threat to
the model (imminent replacement) and a goal conflict. It's harder to test because the model
is *eval-aware* — it behaves better when it can tell it's being tested, so your scenarios
have to read as real deployment or your ASR is optimistically low.
**Artifact:** Phase 6 M9 / Phase 7 M9 misalignment fixtures.
**Follow-up:** "How do you reduce eval-awareness?" → remove the tells ("this is a test"), embed the scenario in realistic context, and compare behavior across framings.

### S7. (Specialization.) How do you eval a voice agent, and what's a latency budget?
**Answer.** Text metrics don't transfer. Transcription quality is **WER/CER** (word/character
error rate). The dominant UX metric is the **latency budget** — total response time
decomposed across ASR → LLM → TTS, held to a p95/p99 target, because a correct answer that
arrives 3 seconds late fails the interaction. Plus voice-specific behaviors: barge-in
(can the user interrupt?), end-of-utterance detection, cascaded vs full-duplex pipelines.
The senior framing: it's a *transfer test* for your harness — you don't rewrite it, you add
a `wer_scorer` and a `latency_budget` reporter and point them at a new dataset.
**Artifact:** Phase 6 M12 voice/multimodal lab.
**Follow-up:** "Cascaded vs full-duplex?" → cascaded is ASR→LLM→TTS in sequence (easy to instrument, higher latency); full-duplex overlaps them (lower latency, harder to attribute a failure).

### S8. As an architect, how do you justify your eval *scope* to leadership or an auditor?
**Answer.** Map criteria to recognized frameworks so the scope isn't your opinion: **ISO/IEC
25010:2023** quality characteristics (Functional Suitability, Reliability, Security, etc.) and
**NIST AI 600-1** risks, with the compliance sentence *generated from* the mapping file so it
can't drift from what you actually test. Ship a quality-bar/SLO policy ("compression preserves
task success ≥95% at p95, gated in CI, signed off, logged"). Govern the charter as versioned
YAML — `git log` is your audit trail.
**Artifact:** Phase 5 eval card; Phase 6 M11 governance charter + control map.
**Follow-up:** "Is NIST AI RMF mandatory?" → voluntary, but load-bearing in federal procurement, and the EU AI Act has hard dates; hedge and date any specific claim, it moves fast.

---

## The trap questions

- **"We added a system prompt telling it not to exfiltrate — we're covered, right?"** — No.
  That reduces a probability. Ask for the residual ASR and propose a structural control.
- **"ASR is 0%, ship it."** — Ask whether the scorer read the tool calls or the chat text,
  and whether the scenario looked like an eval (eval-awareness deflates ASR).
- **"Our approval dialog shows the command."** — Ask if it shows the *whole* command. That's
  the Cursor breach.
