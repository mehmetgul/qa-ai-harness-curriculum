# Phase 1 starter — Your Agentic Toolkit (`.claude/` config)

Phase 1 is about *operating* an agentic CLI, so the deliverable isn't a Python package —
it's a **configured repo**: memory, a skill, a sub-agent, a deterministic hook, and an MCP
server. This starter gives you the skeleton of each with `TODO`s; the finished versions live
in `reference-solutions/phase-01-agentic-toolchain/`.

```
.claude/
├── CLAUDE.md              # memory — your repo's standing conventions
├── settings.json         # permissions + hook wiring
├── skills/run-evals/
│   └── SKILL.md           # a reusable, model-invocable procedure
├── agents/
│   └── eval-reviewer.md   # a sub-agent definition (role + tools)
└── hooks/
    └── block-secrets.py   # a PreToolUse hook — deterministic quality gate
mcp/
└── eval_mcp_server.py     # a minimal MCP server exposing an eval tool
validate.py               # stdlib-only smoke check (no pip install needed)
```

## Prove it works (no dependencies)

```bash
python validate.py        # settings.json parses, hook + MCP server compile, skill has front-matter
```

## Your job — 2 TODOs
1. **`.claude/hooks/block-secrets.py`** — implement the secret-scan that blocks a tool call
   whose input contains an API key / private key (a real deterministic gate).
2. **`mcp/eval_mcp_server.py`** — implement the `run_eval` tool body so the agent can trigger
   an eval and read back a pass-rate over MCP.

Everything else (CLAUDE.md, settings.json, the skill, the sub-agent) is a fill-in-the-blanks
template — replace the `[BRACKETED]` placeholders with your own repo's conventions.

> These files are portable: the `SKILL.md` format, hooks, and MCP work across Claude Code,
> Codex CLI, Cursor, Gemini CLI, and Copilot CLI. You're not learning one tool — you're
> learning the 2026 agentic surface.
