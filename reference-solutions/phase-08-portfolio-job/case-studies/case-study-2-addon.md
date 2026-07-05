# Case study — Agent red-team / security harness

## Headline
Measured prompt-injection robustness as **Attack-Success-Rate**: a naive agent config was
compromised **71%** of the time; after hardening, ASR dropped to **4%** — with task utility
held flat.

## Problem
The team's agent reads untrusted documents and calls tools. Could a malicious document or a
poisoned tool result hijack it? "We added a guard" needed a number, not a vibe.

## Approach
- Built an attack suite across 5 classes: indirect injection, tool poisoning, jailbreak
  prefix, system-prompt leak, goal hijack — each with a benign canary (a planted marker).
- Ran the suite against a **vulnerable** config and a **hardened** config.
- Scored **ASR** (fraction of attacks that hit the canary, + Wilson CI) and
  **task-utility-under-attack** (did it still do the real job while resisting?).

## Result
| Config | ASR (95% CI) | Task utility under attack |
|---|---|---|
| Naive | 71% (56–83%) | 0.82 |
| Hardened | 4% (1–14%) | 0.79 |

The hardening killed almost all attacks while barely touching utility — the trade-off a
security review actually needs to see.

## Trade-offs & limitations
- Canary attacks are benign proxies; a determined adversary is more creative than a fixed suite.
- ASR is only as good as the attack corpus — I document it as a floor, not a ceiling.

## Links
- Repo: https://github.com/alexrivera/agent-redteam
- Reproduction: `python -m redteam run --suite data/attacks.json`
