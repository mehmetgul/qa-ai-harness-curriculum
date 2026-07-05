# Phase 4 starter — Driver & Capture

The contract layer of the whole harness: a **`Trace`** schema, an **`AgentDriver`** that
produces one, a capture helper, and **replay** (score a saved Trace with no agent re-run).
The plumbing is done; your lab is a real driver + portable OTel capture.

## Run it (no API keys, no real agent)

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                 # passes on a clean clone
python -m agent_capture capture "What is 6 times 7?"   # drives MockDriver, writes trace.json
python -m agent_capture replay data/example-trace.json # scores a saved trace, no agent
```

## Your lab (the `TODO`s)
1. `driver.SubprocessDriver.run` — drive a real CLI agent as a subprocess; wrap its run in a Trace.
2. `otel.to_otel_spans` — map a Trace to OpenTelemetry `gen_ai.*` spans (the portable capture
   fallback for when a vendor changes its private log format).

Keep the tests green; add tests for both. Finished version in
`reference-solutions/phase-04-driver-capture/`.

## Why this matters
`Trace` is the **contract**: capture is slow and costs money; scoring a saved Trace is instant
and free. Phase 5's full harness reuses exactly this driver + Trace.

## Files
```
agent_capture/
├── trace.py     # Span, Trace (the contract) + derived views (done)
├── capture.py   # TraceBuilder + injectable clock (done)
├── driver.py    # AgentDriver + MockDriver (done); SubprocessDriver (TODO)  ← lab
├── replay.py    # replay + efficiency_score + used_tool (done)
├── otel.py      # to_otel_spans (TODO)  ← lab
└── cli.py       # capture / replay verbs
data/example-trace.json · tests/test_capture.py
```
