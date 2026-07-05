# Phase 7 reference — Build-to-Test (a minimal agent + judge, finished)

The completed tiny agent + judge. Both starter TODOs are solved:

1. **`agent.py` → `ReActAgent.run`** — the ReAct step loop: render the transcript, ask the
   LLM for the next step, regex-parse `Action: tool[args]`, dispatch via `run_tool`, append
   the observation, and stop on `Final:` (or `budget` when steps run out). Unknown tools,
   bad args, and unparseable output all come back as `Error: ...` observations — the loop
   never crashes.
2. **`judge.py` → `efficiency_score`** — the 0..1 process score: wrong answer → `0.0`;
   correct → `1.0` minus `STEP_PENALTY` per extra step minus `WRONG_TOOL_PENALTY` if the
   ideal tool went unused.

**Try the starter first.**

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                  # green — scripted MockLLM, injected judge_fn
python -m react_agent run "what is 6 times 7?"
python -m react_agent run "What is 6 times 7? (agent wanders)"
```

## The finding it demonstrates

Two tasks reach the **same right answer** by different routes — and the judge's *efficiency*
score is the only thing that tells them apart:

| Task | Policy | Steps | Tools | end-state | efficiency |
|---|---|---|---|---|---|
| `what is 6 times 7?` | `mult_direct` | 1 | calculator | ✅ pass | **1.00** |
| `... (agent wanders)` | `mult_wander` | 3 | search, search, calculator | ✅ pass | **0.60** |

`mult_direct` computes the answer in a single `calculator[6*7]` step. `mult_wander` gets the
same `42`, but only after two dead-end `search` calls (each captured as an `Error:`
observation, not a crash) — so it loses `2 × STEP_PENALTY = 0.4`. A plain pass/fail eval
calls these identical; the trajectory judge does not. That gap — *how* the agent worked, not
just whether it landed — is the whole reason a judge grades the trajectory.

## What the reference tests add over the starter

- the loop solves the calculator and search tasks, and the wander task takes 3 steps for the
  same answer
- failure modes are captured, not raised: unknown tool, bad args, unparseable output, and a
  budget cutoff when the model never emits `Final:`
- efficiency is `1.0` for direct, `1.0 − 2·STEP_PENALTY` for wander, `0.0` for a wrong answer,
  and penalised when the ideal tool is skipped
- the end-to-end story: both arms `pass` end-state, but `efficiency(direct) > efficiency(wander)`
- the fuzzy `judge_answer` path runs keyless via an injected `judge_fn`

## Layer map

| Layer | File | Job |
|---|---|---|
| 1 Tools | `tools.py` | `calculator` (safe arithmetic) + `search` (canned facts); errors are data |
| 2 LLM | `llm.py` | `LLM` interface · scripted `MockLLM` · `RealLLM` stub (lazy openai) |
| 3 Agent | `agent.py` | the ReAct loop + vendored `Trajectory`/`Step` model |
| 4 Judge | `judge.py` | end-state correctness + efficiency score + fuzzy `judge_answer` |
| — CLI | `cli.py` | `react run <task>` — trajectory + verdict |
