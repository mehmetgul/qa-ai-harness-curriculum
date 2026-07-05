#!/usr/bin/env python3
"""A minimal Model Context Protocol (MCP) server — the 2026 integration standard.

MCP lets any agentic client (Claude Code, Cursor, Codex, Gemini, Copilot) call your tools
over a common protocol. This stub speaks the JSON-RPC-ish shape MCP uses (`tools/list`,
`tools/call`) over stdin/stdout so you can see the contract without the SDK. In production
you'd use the official `mcp` package — but the mental model is exactly this: expose tools,
answer calls, return content.

Run the built-in self-check:  python mcp/eval_mcp_server.py --selfcheck
"""
from __future__ import annotations

import json
import sys
from typing import Any, Dict

TOOLS = [
    {
        "name": "run_eval",
        "description": "Run the eval suite for a given task set and return the pass-rate.",
        "inputSchema": {
            "type": "object",
            "properties": {"suite": {"type": "string"}},
            "required": ["suite"],
        },
    }
]


def run_eval(suite: str) -> Dict[str, Any]:
    # A real server shells out to your eval CLI and parses results.json. Here we return a
    # deterministic result so the MCP contract is testable offline: pass-rate derived from
    # the suite name, plus a count.
    seed = sum(ord(c) for c in suite)
    n = 20
    passed = 12 + (seed % 7)  # 12..18 of 20
    return {"suite": suite, "n": n, "passed": passed, "pass_rate": round(passed / n, 3)}


def handle(request: Dict[str, Any]) -> Dict[str, Any]:
    method = request.get("method")
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        params = request.get("params", {})
        name = params.get("name")
        args = params.get("arguments", {})
        if name == "run_eval":
            result = run_eval(**args)
            return {"content": [{"type": "text", "text": json.dumps(result)}]}
        return {"error": f"unknown tool: {name}"}
    return {"error": f"unknown method: {method}"}


def _selfcheck() -> int:
    listed = handle({"method": "tools/list"})
    assert any(t["name"] == "run_eval" for t in listed["tools"]), "run_eval not advertised"
    print("MCP server OK - advertises:", ", ".join(t["name"] for t in listed["tools"]))
    return 0


def main() -> int:
    if "--selfcheck" in sys.argv:
        return _selfcheck()
    # stdio loop: one JSON request per line -> one JSON response per line
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            print(json.dumps(handle(json.loads(line))), flush=True)
        except Exception as exc:  # errors as data, never crash the server
            print(json.dumps({"error": f"{type(exc).__name__}: {exc}"}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
