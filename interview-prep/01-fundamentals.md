# 01 — Fundamentals

LLM/agent basics, sampling, tokens, reasoning models. The warm-up round: get these
crisp and fast, because time spent fumbling here is time you don't get for the harness
questions that actually differentiate you.

> **Drill format:** answer out loud in ≤90 s, name the **artifact** that proves it, note
> the **follow-up**. If you can't name an artifact, that's a gap to close before you apply.

---

### F1. What is a token, and why does a *tester* care?
**Answer.** A token is a sub-word chunk — the unit the model actually reads and bills by.
Testers care for two concrete reasons: **cost** is per-token, so a "cheap" model with a
verbose output can cost more per task than an expensive terse one; and **latency** scales
with output tokens, so tail latency is a token-count problem. Non-English text and code
tokenize less efficiently (more tokens per character), which silently inflates both.
**Artifact:** Phase 0 provider-comparison CLI (per-call token + cost + latency).
**Follow-up:** "How would you budget a 900-run eval?" → cost = Σ(in·price_in + out·price_out); pin prices, and for reasoning models add the thinking tokens you can't see.

### F2. Same prompt, `temperature=0`, two different outputs. How? And how do you test a system that does that?
**Answer.** `temperature=0` is greedy decoding, not a guarantee: batching, floating-point
non-associativity on GPUs, and silent provider-side model updates all reintroduce
variance. You test it the way you'd test any flaky system — **statistically, not with
equality assertions**. Assert *properties*, run *replicates*, and report a rate with a
confidence interval, never a single pass/fail.
**Artifact:** Phase 0 determinism lab.
**Follow-up:** "So how many runs?" → depends on the effect you need to detect; compute the MDE (see [02-eval-design](02-eval-design.md) E4). Don't say "a few."

### F3. How does evaluating a reasoning model differ from a standard one? Why not score the thinking trace?
**Answer.** Two differences. First, **cost**: reasoning tokens dominate the bill and are
often invisible, so `Δcost` must be `Δ(input + thinking + output)` — quoting output-token
savings as cost savings is a classic overstatement. Second, **faithfulness**: the visible
chain-of-thought is *legible* but not *faithful* — models reach answers by paths their
narration doesn't reflect, and reveal rates for injected hints are low. So you score the
**final answer** against an independent verifier or key, never the monologue. Show the
judge the trace and it inherits the model's confidence and passes confident-wrong answers.
**Artifact:** Phase 0 Module 10 reasoning-vs-standard lab.
**Follow-up:** "How do you detect reward hacking if you can't trust the CoT?" → behaviorally — does the answer flip when you inject a hint? — not by reading the reasoning.

### F4. What's the difference between the Agent SDK and the raw Client SDK, and when does it matter for testing?
**Answer.** The Client SDK gives you the raw messages API — *you* write the tool-execution
loop. The Agent SDK ships the loop, built-in tools, and context management. For *testing*,
the distinction is the trust boundary: with the Client SDK you can instrument every step
of the loop yourself; with the Agent SDK you're testing someone else's loop and have to
capture its trace externally (subprocess + session store, or OTel).
**Artifact:** Phase 1 headless/SDK lab; Phase 4 drivers.
**Follow-up:** "Which would you build a harness around?" → whichever the SUT actually is — you test the product as shipped, not a reimplementation.

### F5. What is prompt caching and when does it change your test design?
**Answer.** Providers cache a stable prompt prefix so repeated calls with the same leading
context bill the cached portion at a fraction of the price and return faster. It changes
test design because a naive cost measurement over an eval suite that shares a system prompt
will *undercount* if caching is on and *overcount* if you assume it — so you pin whether
caching is active and report it, the same way you pin the model snapshot.
**Artifact:** Phase 0 caching lab.
**Follow-up:** "Does it affect correctness?" → no, it's a cost/latency lever; but a cache that serves a stale prefix across a prompt change is a real bug worth a test.

---

## The trap questions (they're testing your honesty, not your recall)

- **"Isn't `temperature=0` deterministic?"** — Saying "yes" fails the question. The
  interviewer knows it isn't and is checking whether you do.
- **"Your reasoning model got 100% — great, right?"** — Ask what it cost. A reasoning
  model that doubles accuracy at 8× the token bill may be the wrong call, and noticing that
  is the point.
