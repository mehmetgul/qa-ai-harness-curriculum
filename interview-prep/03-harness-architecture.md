# 03 — Harness Architecture

Drivers, capture, trajectory scoring, the 6 layers. This is the systems-design round —
expect a whiteboard. The interviewer wants to see that you can separate concerns and that
you know *why* each seam exists, not just that it does.

> **Drill format:** answer in ≤90 s, name the artifact, note the follow-up.

---

### A1. Why separate the driver from the capture layer?
**Answer.** The driver *runs* the agent (start, send task, wait, stop); capture *records*
what it did into a structured Trace. Separating them means you can capture once and re-score
forever — iterate on scorers against saved traces without paying to re-run the agent, and
swap the backend (CLI, SDK, HTTP) behind one interface without touching your scorers. It's
the WebDriver split: driving Chrome and asserting on the page are different jobs.
**Artifact:** Phase 4 AgentDriver library + replay.
**Follow-up:** "What's your Trace contract?" → a vendor-neutral shape: turns, tool-calls, tool-results, token-usage, final-state, with relative timestamps.

### A2. End-state scoring vs trajectory scoring — what's the difference and when do you need both?
**Answer.** End-state asks *was the result correct* (pytest passes, the file exists, the SQL
returns the right rows). Trajectory asks *how efficiently did it get there* (turns, tool
calls, tokens, cost, refusals, excess turns). You need both because two agents can reach the
same answer at 3× the cost, and a plain LLM eval can't see that — `cost_per_correct` is the
metric that goes on the slide. A treatment can also hold end-state flat while degrading the
*path*, which only trajectory scoring catches.
**Artifact:** Phase 5 trajectory + end-state scorers.
**Follow-up:** "How do you score the trajectory without over-fitting to one 'right' path?" → grade *properties* (did it verify before committing?), not a fixed script — Agent-as-a-Judge on the process, per Anthropic's Jan-2026 guidance.

### A3. Your capture parses a vendor's private SQLite schema. The vendor changes it overnight. What's your fallback?
**Answer.** The vendor-specific parser is the `By.XPATH` of agent testing — it works and it
breaks whenever the vendor reorganizes. The portable fallback is **OpenTelemetry GenAI
semantic conventions** (`gen_ai.*` spans): a vendor-neutral contract that any instrumented
agent emits, so one parser generalizes across tools. I write the SQLite parser once by hand
precisely so I understand what OTel is buying me when I switch to it.
**Artifact:** Phase 4 M11 OTel capture lab.
**Follow-up:** "The OTel GenAI spec is still 'Development' status — risk?" → yes; read attributes defensively and pin `OTEL_SEMCONV_STABILITY_OPT_IN`; track the spec as a skill.

### A4. How do you make an agent eval deterministic enough to test?
**Answer.** You don't make the *agent* deterministic — you make the *harness* deterministic
around it. Pin model snapshots (never `-latest`, which redefines your baseline silently),
`temperature=0`, pinned git fixtures for the working directory, injectable clocks so
timestamps are stable in tests, seeded replicate IDs, and a mock driver so the whole harness
is green on a clean clone with no keys. Then the *only* non-determinism left is the agent's,
which is the thing you're measuring.
**Artifact:** Phase 4/5 mock driver + StepClock; deterministic-seeds design.
**Follow-up:** "Why ban `datetime.now()` in scorer code?" → it makes tests non-reproducible and can leak wall-clock into results; inject the clock.

### A5. Walk me through your retry policy. What do you retry and what do you never retry?
**Answer.** Retry **only transient infrastructure errors** (rate limits, network). Never
retry a run that produced a Trace — even a wrong answer is the experiment result, and
retrying it until it passes is the single most common way to silently corrupt eval numbers.
A logic error is data too. And check the budget *before* the call, flush results line-by-line
so a crash never loses the batch.
**Artifact:** Phase 5 orchestration `run_one` / `run_grid`.
**Follow-up:** "How do you know a retry didn't bias the result?" → because a produced-Trace run is never retried; retries only replace never-completed runs.

### A6. Walk me through your end-to-end harness. What did you measure, and what's the honest CI?
**Answer.** (Your capstone.) The 6 layers — driver, capture, environment, scorers,
orchestration, reporting — with Trace as the contract between them, each independently
testable. I measured caveman (a terse-output instruction) vs baseline on Copilot CLI:
`ΔASR`, `Δcost_per_correct`, and pass-rate, across ~50 tasks × 3 seeds × 2 arms. The honest
part is the CI: 900 runs is ~50 *effective* paired tasks, so I bootstrap over tasks (not
runs) and state the MDE — at that N I could only detect large effects, and my pass-rate
result was a null I report as a null.
**Artifact:** Phase 5 capstone report.
**Follow-up:** "Your headline is a null result?" → yes, and reporting it honestly is the point; "no significant change in correctness, X% cost saving" is a real finding.

---

## Whiteboard prompt you should be able to draw cold

> "Sketch a harness that A/Bs an agent CLI and tells me where each concern lives."

Six boxes, Trace as the line between capture and everything downstream:

```
 [Driver] --runs--> agent --> [Capture] --Trace--> [Scorers: end-state + trajectory]
    ^                                                        |
 [Environment: pinned fixtures]                              v
                              [Orchestration: plan/retry/budget] --> [Reporting: stats + card]
```

Say out loud why the Trace line matters: everything left of it is vendor-specific and
changes; everything right of it is yours and stable. That sentence is the whole round.
