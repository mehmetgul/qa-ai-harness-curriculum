#!/usr/bin/env python3
"""Stdlib-only smoke check — no pip install needed. Proves the config is structurally valid.

The starter passes this as-is (structure is fine even with the TODOs open). The reference
version additionally checks that the hook actually blocks a key and the MCP tool returns a
pass-rate.
"""
from __future__ import annotations

import json
import py_compile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(label: str, ok: bool) -> bool:
    print(f"  [{'OK' if ok else 'FAIL'}] {label}")
    return ok


def main() -> int:
    results = []

    # settings.json is valid JSON and wires the hook
    settings = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))
    results.append(check("settings.json parses", isinstance(settings, dict)))
    results.append(check("PreToolUse hook wired", "PreToolUse" in settings.get("hooks", {})))

    # python files compile
    for rel in [".claude/hooks/block-secrets.py", "mcp/eval_mcp_server.py"]:
        try:
            py_compile.compile(str(ROOT / rel), doraise=True)
            results.append(check(f"{rel} compiles", True))
        except py_compile.PyCompileError as exc:
            results.append(check(f"{rel} compiles ({exc})", False))

    # SKILL.md / agent have YAML front-matter with name+description
    for rel in [".claude/skills/run-evals/SKILL.md", ".claude/agents/eval-reviewer.md"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        fm = text.startswith("---") and "name:" in text and "description:" in text
        results.append(check(f"{rel} has front-matter", fm))

    ok = all(results)
    print("\nVALIDATE:", "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
