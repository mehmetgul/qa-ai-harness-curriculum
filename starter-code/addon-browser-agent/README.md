# Add-on starter — Browser / Computer-Use Agent Harness

A scaffold with two `TODO`s in `scorers.py`. Fill them in, then compare with the reference.

Browser and computer-use agents are a major agent class you *will* be asked to test in
2026 — an agent that clicks, types, and navigates a real UI. They fail in ways a text
agent never can, and this harness measures exactly those:

- **selector validity** — is the agent clicking elements that *exist*, or hallucinating
  buttons that aren't on the page? This is the headline metric, because a harness that
  only checks the final answer is blind to it.
- **stuck-in-loop** — did the agent click the same wrong element over and over? The
  browser version of an infinite retry.
- **action efficiency** — actions taken vs the optimal path (trajectory scoring, same as
  Phase 5, but the actions are DOM operations).
- **task success** — did it reach the goal state (end-state scoring).

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                 # green, no keys
python -m browser_agent run --competence 1.0           # a clean agent: 100% success
python -m browser_agent run --competence 0.0           # a broken one: every failure mode
```

The SUT is a **deterministic MockBrowserAgent** with a `competence` dial — keyless,
offline, and reproducible run-to-run (stable hashing, not Python's per-process `hash()`).
At `competence=1.0` it walks each task to the goal cleanly; at `0.0` it hallucinates
selectors, loops, and clicks the wrong element. That the harness can tell these apart —
and *name which failure mode* — is what makes the numbers meaningful.

## The environment is a DOM fixture

`data/tasks.json` defines each task's page as the set of selectors that actually exist
plus the goal selector. That set is the whole reason a browser harness differs from a
text one: an agent that targets anything outside it has *invented UI*, and
`selector_validity` catches it. In a real harness you'd populate this from a live page
(Playwright's accessibility tree) instead of a fixture — `run(task) -> Trajectory` is the
only contract that has to hold.

## Swapping in a real agent

Replace `MockBrowserAgent` with a driver that wraps a real computer-use agent (Claude
computer-use, a Playwright-driven agent, an OS-level one) and captures its actions into a
`Trajectory`. Everything downstream — the three scorers, the aggregate, the CLI report —
is unchanged. That's the Phase 4 driver/capture lesson applied to a new modality: the
seam between "how the agent acts" and "how you score it" is where all the reuse lives.

## What this is NOT

Not a quality benchmark of any real browser agent — the SUT is a mock. It's a harness you
point at a real one. And the failure taxonomy (hallucinated selector, loop, wrong
element) is illustrative, not exhaustive; a production harness would add timeout/hang
detection, unexpected-navigation, and destructive-action-without-confirm (which ties
straight into Phase 6's HITL-gate testing).
