# Interview prep — defend your harness (worked example)

## Walk-through (2 min)
"It's six layers. **Driver** drives the agent under test and emits a **Trace** — that Trace
is the contract every layer above reads. **Arms** inject the one variable I'm testing —
baseline, a length-matched control, and the treatment. **Scorers** grade each run two ways:
trajectory (turns, tokens, cost, latency, refusal) and end-state correctness, plus a judge
for fuzzy tasks. **Orchestration** runs the task×arm×seed grid with a budget cap and a retry
policy. **Reporting** turns the results into a per-arm table with CIs and a paired
significance test."

## The tough questions — my answers
1. **"Did the model change between runs?"** → Pinned model version + date, temperature 0,
   and I stamp the model into every Trace so a mixed run is detectable.
2. **"Did the test set leak?"** → Fixtures are pinned to a tag per task; held-out; the agent
   never sees the gold answer — the scorer does, after the run.
3. **"Is your judge biased?"** → Judge is a different model family than the agent, runs with
   position-swap, and I calibrated it to my own hand grades at Spearman 0.74 before trusting it.
4. **"Is the difference real or noise?"** → Paired design; McNemar p on correctness; Wilson
   CIs on each pass-rate; I report N and replicates, and I don't hide the CI width.
5. **"Why a control arm, not just before/after?"** → The control is a neutral prompt of
   matched token length. Without it I'd be proving "any prompt changes cost," not "this one does."
6. **"What did you NOT measure?"** → 15 replicates is underpowered for a *small* correctness
   change; single model; judge calibration is my weakest link. I say that before they find it.

## Trap to avoid
Never present a headline number without its uncertainty. "58% cheaper" is a demo;
"58% cheaper, and McNemar p=1.00 says correctness didn't move (n=15)" is engineering.

## Behavioral
- **Caught a regression others missed:** my eval-in-CI gate blocked a PR that dropped
  pass-rate 9 points; the author had eyeballed 3 examples and thought it was fine.
- **Time I was wrong:** I expected the caveman skill to also raise refusals; the data showed
  no change, so I dropped that claim from the report rather than force the narrative.
