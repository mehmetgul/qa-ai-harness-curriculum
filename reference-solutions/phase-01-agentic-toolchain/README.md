# Phase 1 reference — Your Agentic Toolkit (`.claude/` config, finished)

The completed configured repo. Both TODOs are solved and `CLAUDE.md` is filled in for the
real `agent-harness` project so you can see a worked example (not just a template).

- **`.claude/hooks/block-secrets.py`** — the secret scan is implemented: any tool input
  carrying an API key / private key / GitHub PAT is blocked (exit 2) before it runs.
- **`mcp/eval_mcp_server.py`** — `run_eval` returns a deterministic pass-rate, so the MCP
  contract (`tools/list` → `tools/call`) is exercisable offline.

**Try the starter first.**

## Prove it works (no dependencies)

```bash
python validate.py                              # structure + hook blocks a key + MCP returns pass-rate
python mcp/eval_mcp_server.py --selfcheck       # server advertises run_eval
echo '{"tool_input":{"command":"echo sk-ant-'"$(python -c 'print("A"*30)')"'"}}' \
  | python .claude/hooks/block-secrets.py; echo "exit=$?"   # -> BLOCKED, exit=2
```

## What's in here
| File | Role |
|---|---|
| `.claude/CLAUDE.md` | memory — filled in for the harness repo |
| `.claude/settings.json` | permissions + PreToolUse hook wiring |
| `.claude/skills/run-evals/SKILL.md` | a named, reusable runbook |
| `.claude/agents/eval-reviewer.md` | a read-only reviewer sub-agent |
| `.claude/hooks/block-secrets.py` | deterministic secret-blocking gate |
| `mcp/eval_mcp_server.py` | minimal MCP server exposing `run_eval` |
| `validate.py` | stdlib smoke check (structure + behaviour) |

> Portable across Claude Code, Codex CLI, Cursor, Gemini CLI, Copilot CLI — the `SKILL.md`
> format, hooks, and MCP are the shared 2026 agentic surface.
