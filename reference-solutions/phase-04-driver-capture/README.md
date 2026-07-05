# Phase 4 reference — Driver & Capture (finished)

Completed version with a real **`SubprocessDriver`** (drives any CLI agent) and portable
**OTel `gen_ai.*` capture**. **Try the starter first.**

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                 # green — uses python itself as a stand-in agent
python -m agent_capture capture "What is 6 times 7?"
python -m agent_capture replay data/example-trace.json
```

## What's implemented over the starter
- `driver.SubprocessDriver.run` — runs `[*command, task]` (or substitutes a `{task}` token),
  captures stdout + latency + exit code into a Trace, and **captures failures as data**
  (non-zero exit → `success=False`, not a crash). Tested by driving the Python interpreter.
- `otel.to_otel_spans` — maps each Span to an OpenTelemetry GenAI span dict
  (`gen_ai.operation.name`, `gen_ai.request.model`, `gen_ai.usage.output_tokens`,
  `gen_ai.tool.name`) — the portable fallback when a vendor's private log format changes.

Phase 5's full harness imports this exact `AgentDriver` + `Trace`.
