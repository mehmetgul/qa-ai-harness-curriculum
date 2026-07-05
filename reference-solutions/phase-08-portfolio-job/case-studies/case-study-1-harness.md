# Case study — Caveman-vs-Copilot agent harness

## Headline
A terse-output system-prompt skill cut coding-agent **cost-per-task by 58%** ($0.00046 →
$0.00019/run) with **no correctness regression** (paired McNemar exact p = 1.00 over 15 pairs).

## Problem
A team wanted to ship a "caveman" instruction that makes their coding agent answer more
tersely, expecting a token-cost win — but nobody could say whether it *also* quietly hurt
task success. "Feels cheaper" is not a number you can ship on.

## Approach
- Built the 6-layer harness: driver → trace → arms → scorers → orchestration → report.
- Three arms to isolate the variable: **baseline** (no prompt), **control** (a neutral prompt
  of matched length), **treatment** (the caveman skill). The control rules out "any prompt
  would do this."
- Scored every run on **trajectory** (turns, tokens, $ cost, latency, refusal) *and*
  **end-state** correctness — cost and correctness are different axes.
- **Paired design**: same task×seed on every arm, so I could run McNemar on the discordant
  pass/fail pairs and report Wilson CIs on each arm's pass-rate.

## Result
| Metric | Baseline | Treatment | Δ |
|---|---|---|---|
| Pass-rate | 80% (55–93%) | 80% (55–93%) | 0 |
| Mean turns | 6.3 | 4.4 | −30% |
| Mean $/run | $0.00046 | $0.00019 | **−58%** |
| Correctness (McNemar) | — | — | p = 1.00 (no change) |

The story the data tells: **big cost win, zero correctness cost.** That's a ship.

## Trade-offs & limitations
- 15 paired replicates is enough to see a large cost effect but underpowered for a small
  correctness change — I report the CI width honestly rather than claiming "identical."
- Judge-graded task categories used a different model family than the agent, with
  position-swap; still, judge calibration (Spearman 0.74 vs my hand grades) is the weakest link.
- Single model under test; the effect could differ on a larger model.

## Links
- Repo: https://github.com/alexrivera/agent-harness
- Reproduction: `python -m agent_harness run --seeds 3 && python -m agent_harness report`
