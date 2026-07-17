# 05 — Behavioral / Project Walkthrough

The round most technical candidates under-prepare and lose. For an eval role the behavioral
questions are really *honesty* questions — the whole field runs on trusting the person who
reports the number. Answer with STAR-Q (Situation, Task, Action, Result, **Quantified**),
and let the honest answer be the strong one.

> **Drill format:** ≤2 min per story, one metric, one artifact. Rehearse three stories cold.

---

### B1. Tell me about a real failure your harness caught that a human review would have missed.
**What they're testing:** that you've actually run the thing, and that you know what a
harness is *for* (catching what eyeballs miss at scale).
**Shape your answer:** a specific trace where the end-state looked fine but the trajectory
scorer flagged it — e.g. the agent reached the right answer but via 3× the tool calls, or
an exfiltration that landed while the chat transcript read clean. Name the metric that
caught it (`cost_per_correct`, action-sequence ASR).
**Artifact:** the run log + the scorer.

### B2. Show me a result you reported that was *less* impressive than the demo suggested. How did you handle it?
**What they're testing:** the core principle of the whole field — honest measurement. This
is the most important behavioral question for an eval role. A candidate who's never had a
null result either hasn't run enough or isn't telling you about it.
**Shape your answer:** your capstone's honest finding — "the two-arm number looked like +40pp;
the three-arm control showed the real effect was +2.5pp and my N couldn't even detect that,
so I reported a null on correctness with the cost saving." The move is: you *found* the
overstatement in your own work and published the smaller true number.
**Artifact:** Phase 5 capstone limitations section.

### B3. You're two weeks into the role and told to "set up evals." What do you do in week 1?
**What they're testing:** that you don't cargo-cult a framework on day one.
**Shape your answer:** **error-analysis first.** Before building any judge or picking a tool,
hand-label a few dozen real traces and open-code the failure modes — you can't design a
scorer for failures you haven't seen. *Then* pick the smallest tool that fits, wire one honest
metric into CI, and expand. Building the judge before looking at the data is how you get a
confident, precisely-wrong number.
**Artifact:** your Phase 2 failure-analysis lab as the template.

### B4. Tell me about a time you disagreed with a "the number looks good" conclusion.
**What they're testing:** whether you'll defend rigor under social pressure — the p-hacking
and clustering traps arrive as *someone else's* happy result you have to question.
**Shape your answer:** a case where a pass-rate delta was significant on naive stats but the
cases clustered, so the honest clustered CI crossed zero — and you said so before it shipped.
Frame it as protecting the team from a claim that wouldn't replicate, not as being right.

### B5. Walk me through your favorite thing you built in this bootcamp.
**What they're testing:** genuine engagement and depth — can you go three levels down when
they poke?
**Shape your answer:** pick the artifact you understand best (usually Phase 4 driver/capture
or Phase 6 security), and be ready for "why did you design it that way?" three times. Depth
beats breadth here; one system you can defend cold beats a tour of eight.

---

## STAR-Q worked example (memorize the shape, not the words)

> **Q:** "Tell me about a result that was less impressive than it first looked."
>
> **S** — My capstone measured whether a terse-output instruction saved cost on an agent CLI.
> **T** — Report whether it was worth shipping, honestly.
> **A** — The naive baseline-vs-treatment pass-rate gap was +40 points, which looked like a
> slam dunk. But I'd built a length-matched control, and treatment-vs-control was +2.5 points.
> Then I ran the MDE at my N and found I couldn't reliably detect anything under ~30 points
> anyway — so even the +2.5 was below my resolution.
> **R** — I reported a **null result on correctness** with a measured cost saving and a stated
> MDE, and recommended enabling the feature only for the workloads where the cost win was real.
> **Q** — +2.5pp real effect (95% CI crossing zero), ~X% cost reduction, N=50 paired tasks,
> MDE ~30pp — all in the eval card.

The version of you that reports the null is more hireable than the version that reports the
+40. In an eval role, that's not a platitude — it's the job.
