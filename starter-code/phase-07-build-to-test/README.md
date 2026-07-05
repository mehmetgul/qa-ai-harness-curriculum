# Phase 7 starter — Build-to-Test (a minimal agent + judge)

You spent six phases *testing* other people's agents. Phase 7 flips it: you **build** a tiny
agent, then point a **judge** at it. You can't deeply test what you can't build.

Two things live here, keyless and offline:

```
tools ─▶ llm ─▶ agent (ReAct loop) ─▶ Trajectory ─▶ judge
  1       2         3                     3            4
```

- A **ReAct agent** — the `Thought → Action → Observation` loop every modern agent is built
  on (Copilot CLI, Cursor, Claude Code are all flavours of this). Its LLM is a scripted
  `MockLLM`, so a run is fully deterministic and reproducible — no key, no network.
- A **judge** — grades a run two ways: *end-state* (did the final answer match?) and
  *efficiency* (a 0..1 process score: correct **and** lean beats correct-but-wandering).

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                  # green once you finish the TODOs
python -m react_agent run "what is 6 times 7?"
```

## Your job — 2 TODOs

The DONE layers (tools, the scripted `MockLLM`, the `Trajectory` model, the end-state check)
already pass tests. Two gaps make the agent actually run and the judge actually discriminate:

1. **`agent.py` → `ReActAgent.run`** — the ReAct step loop. Render the transcript, ask the
   LLM for the next step, regex-parse `Action: tool[args]`, dispatch via `run_tool`, append
   the observation, and stop on `Final:` (or when the step budget runs out). Until you do,
   every run returns an empty placeholder trajectory with `success=False`.
2. **`judge.py` → `efficiency_score`** — the 0..1 trajectory score. A wrong answer scores
   `0.0`; a correct one starts at `1.0` and loses `STEP_PENALTY` per extra step and
   `WRONG_TOOL_PENALTY` if the ideal tool was never used. Until you do, every run's
   efficiency reads `0.00` and the judge is blind to *how* the agent worked.

The finished versions live in `reference-solutions/phase-07-build-to-test/` — **try first,
peek after.**

## The story it should tell (once the TODOs are done)

Two tasks, same right answer, different trajectories:

| Task | Policy | Steps | Tool | end-state | efficiency |
|---|---|---|---|---|---|
| `what is 6 times 7?` | `mult_direct` | 1 | calculator | ✅ pass | **1.00** |
| `... (agent wanders)` | `mult_wander` | 3 | 2× search then calculator | ✅ pass | **0.60** |

Same correctness, very different *process* score — which is exactly the signal a plain
pass/fail eval can't see, and the reason a judge grades the trajectory, not just the answer.

## Layer map

| Layer | File | Job |
|---|---|---|
| 1 Tools | `tools.py` | `calculator` (safe arithmetic) + `search` (canned facts); errors are data |
| 2 LLM | `llm.py` | `LLM` interface · scripted `MockLLM` · `RealLLM` stub (lazy openai) |
| 3 Agent | `agent.py` | the ReAct loop + vendored `Trajectory`/`Step` model |
| 4 Judge | `judge.py` | end-state correctness + efficiency score + fuzzy `judge_answer` |
| — CLI | `cli.py` | `react run <task>` — trajectory + verdict |
