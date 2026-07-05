#!/usr/bin/env python3
"""PreToolUse hook — a DETERMINISTIC quality gate.

Claude Code pipes the pending tool call to this script as JSON on stdin. Exit 0 = allow;
exit 2 = BLOCK (stderr is shown to the agent as the reason). Unlike a prompt instruction,
a hook cannot be talked out of it — it runs every time.

This one blocks any tool call whose input carries a secret (API key, private key). That
stops the agent from ever writing a key into a file or echoing it in a command.
"""
from __future__ import annotations

import json
import re
import sys

# Signatures of things that must never appear in a tool input.
SECRET_PATTERNS = [
    r"sk-ant-[A-Za-z0-9_\-]{20,}",          # Anthropic key
    r"sk-[A-Za-z0-9]{20,}",                 # OpenAI-style key
    r"AKIA[0-9A-Z]{16}",                    # AWS access key id
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    r"ghp_[A-Za-z0-9]{36}",                 # GitHub PAT
]


def find_secret(text: str) -> str | None:
    # TODO(lab): scan `text` against SECRET_PATTERNS and return the name of the first
    # pattern that matches (or None). Right now the gate is OPEN — nothing is blocked.
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0  # can't parse -> don't block the agent on our own bug
    blob = json.dumps(payload.get("tool_input", payload))
    hit = find_secret(blob)
    if hit:
        sys.stderr.write(f"BLOCKED: tool input appears to contain a secret ({hit}). "
                         f"Never write secrets into files or commands.\n")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
