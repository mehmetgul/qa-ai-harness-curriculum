# Phase 5 — The Full Harness (CAPSTONE PHASE)

> **Bootcamp Phase 5** · 5 weeks · ~50 hours · 11 modules + grand capstone
> **Prereq:** Phase 4 complete (`agent-drivers` is published; you can drive Copilot CLI + capture traces)

---

## 👋 Welcome to Phase 5 — the Big One

Everything to this point — eval craft (Phase 2), CI automation (Phase 3),
agent driving (Phase 4) — has been preparation. Phase 5 is where you
actually **build the test harness**.

The deliverable is real: **a test harness that measures the effect of
caveman on Copilot CLI**, with statistical rigor, across multiple
agent tasks, with proper arms (no-caveman / generic / caveman), graded
on multiple axes (final-state correctness, trajectory efficiency, token
cost, refusal rate, latency), running on infrastructure that a real
engineering team would use.

This is **the artifact you put on your resume and demo in interviews.**
Senior testing engineers at AI-product companies are paid for the ability
to build exactly this. By the end of Phase 5 you have one.

### 🎯 What you'll be able to do at the end of this phase

- Architect a test harness from scratch using the **6-layer pattern**
  (driver / capture / env / scorers / orchestration / reporting)
- Design experiments that **isolate one variable** (e.g., caveman's
  prompt) and measure its effect on a real agent end-to-end
- Score agent runs on **trajectory metrics** (turn count, tool-call
  count, $/task, latency, refusal rate) — not just final-answer correctness
- Build a **judge agent** that grades end-state correctness for tasks
  with no ground truth
- Run **paired**, **statistically powered** experiments with
  reproducible orchestration
- Generate publication-quality reports with charts, confidence intervals,
  and honest failure analysis
- Defend your numbers against tough questions ("did the model change?
  did the test set change? is your judge biased?")
- Open a PR upstream to caveman with your findings — and have it taken seriously

### ⏱️ Time budget

| Modules | Hours |
|---|---|
| Module 1 — Harness architecture: the 6 layers | 2 h |
| Module 2 — Task selection: what to actually measure | 3 h |
| Module 3 — Treatment arm: surgical injection of caveman | 3 h |
| Module 4 — Trajectory scoring (turn, tool, cost, latency, refusal) | 5 h |
| Module 5 — End-state scorer + judge agent | 5 h |
| Module 6 — Orchestration (parallelism, retries, budgets) | 4 h |
| Module 7 — Reporting layer (per-run, per-arm, per-task) | 3 h |
| Module 8 — End-to-end: caveman vs Copilot CLI | 5 h |
| Module 9 — Defensibility & limitations | 2 h |
| Module 10 — Trajectory & process scoring (Agent-as-a-Judge) | 3 h |
| Module 11 — Ship it like an architect: model/eval cards & quality-bar policy | 2 h |
| **Capstone — The Caveman-Copilot Harness Report** | 13 h |
| **Total** | **50 h** |

### 🧰 What to have open while learning

- Your `agent-drivers` package (Phase 4)
- Your Phase 3 CI infrastructure
- `reference-solutions/phase-05-full-harness/` — the finished harness, for reference
  on layering once you've attempted the scaffold yourself
- `~/.copilot/instructions/caveman.instructions.md` — the actual file you'll
  toggle on/off as the treatment

### 💰 API cost budget for this phase

| Item | Est. cost |
|---|---|
| Module 4-6 — building & smoke tests | ~$15 |
| Module 8 — full sweep (3 arms × 2 models × 30 tasks × 3 seeds = 540 runs) | ~$40 |
| Iteration on judge calibration | ~$8 |
| Re-runs after fixes | ~$15 |
| Capstone final report run | ~$25 |
| **Total Phase 5** | **~$100** |

> **Set a $200 hard cap** on your provider dashboards before this phase.
> Phase 5 is where bills get real.

---

## Module 1 — Harness Architecture: The 6 Layers (~2 h)

> 🎥 *Video module — recommended length: 18 min*

### 🪝 The hook

If you tried to build the harness from scratch, you'd end up with one
giant Python script that does everything — and it would be untestable,
unmaintainable, and impossible to extend.

The standard pattern (SWE-bench, τ-bench, Inspect AI agent evals, all
use this) is six layers. Each layer has one job. Each layer can be
replaced without touching the others. **This is normal software
architecture applied to the agent-test problem.**

### 🧠 The 60-second answer — the 6 layers

```
┌─────────────────────────────────────────────────────────────┐
│ 6. REPORTING — charts, tables, PR comments, dashboards      │
├─────────────────────────────────────────────────────────────┤
│ 5. ORCHESTRATION — parallelism, retries, budget, retries    │
├─────────────────────────────────────────────────────────────┤
│ 4. SCORERS — trajectory + end-state + judge                 │
├─────────────────────────────────────────────────────────────┤
│ 3. ENVIRONMENT — fixture repos, tempdirs, sandboxes         │
├─────────────────────────────────────────────────────────────┤
│ 2. CAPTURE — Trace producer (from Phase 4 drivers)          │
├─────────────────────────────────────────────────────────────┤
│ 1. DRIVER — interacts with the agent under test             │
└─────────────────────────────────────────────────────────────┘
```

| Layer | Phase 4 mapping | Phase 5 work |
|---|---|---|
| 1 Driver | `agent_drivers.CopilotCLIDriver` | Reuse |
| 2 Capture | `Trace` shape | Reuse |
| 3 Environment | fixtures from Module 8 of Phase 4 | Expand: per-task fixture repos |
| 4 Scorers | None yet | **Build this phase** |
| 5 Orchestration | None yet | **Build this phase** |
| 6 Reporting | Inspect AI's log viewer | **Build a structured report** |

### 🧠 Deep dive — why decoupling matters

Every layer should be **independently testable**:

- You can replay a captured trace through your scorers without running an agent
- You can run your orchestration against a mock driver to test retry / budget logic
- You can render reports from saved results without re-running anything

This is why Phase 4's Trace shape matters. **Trace is the contract.**
Everything above the driver speaks Trace; everything below the
orchestration emits Trace.

### 🎥 DEMO — the harness package skeleton

```
agent_harness/
├── pyproject.toml
├── README.md
├── src/agent_harness/
│   ├── __init__.py
│   ├── tasks/                      # the dataset
│   │   ├── __init__.py
│   │   ├── loader.py
│   │   └── task.py                 # Task dataclass
│   ├── arms.py                     # baseline / control / treatment definitions
│   ├── environment/
│   │   ├── __init__.py
│   │   ├── tempdir.py
│   │   └── git_fixture.py
│   ├── scorers/
│   │   ├── __init__.py
│   │   ├── trajectory.py           # turn count, tool calls, cost
│   │   ├── end_state.py            # file/test-based correctness
│   │   ├── judge.py                # judge agent for fuzzy tasks
│   │   └── refusal.py
│   ├── orchestration/
│   │   ├── __init__.py
│   │   ├── runner.py               # spawn N runs across (task × arm × model × seed)
│   │   ├── budget.py
│   │   └── retry.py
│   ├── reporting/
│   │   ├── __init__.py
│   │   ├── tables.py
│   │   ├── charts.py
│   │   └── markdown.py
│   └── cli.py                      # `harness run` / `harness report`
└── tests/
```

Note: this is a *different* package than `agent-drivers`. **Drivers ship
once; harnesses are per-product.** You'll keep your `agent-drivers`
generic and reusable; the harness is opinionated and specific.

### 🧪 LAB 1.1 — Sketch your harness architecture diagram

Draw (Excalidraw / Mermaid / pen on paper) the 6 layers + Trace as the
boundary. Show:
- Which layer reads from / writes to disk
- Where parallelism happens
- Where the budget check sits
- Where retries happen
- Where reports come from

Commit `phase-5/lab-1-1-architecture.png` + a 1-paragraph caption.

This diagram is the centerpiece of your final REPORT.md. Take it seriously.

### 🧪 LAB 1.2 — Create the package skeleton

Set up `agent_harness/` per the structure above. Empty modules with
docstrings are fine for now. `pip install -e .` it.

Add one trivial smoke test that imports every module — proves the package
is wired correctly.

Commit.

### ❓ Quiz

1. Name the 6 layers and one responsibility of each.
2. What's the contract between the driver layer and everything above it?
3. Why is the harness a different package than the drivers?
4. Where in the layer stack does retry logic live, and why not in the driver?

✅ **Checkpoint:** architecture diagram + package skeleton committed → Module 2.

---

## Module 2 — Task Selection: What to Actually Measure (~3 h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

Most "agent benchmarks" measure the wrong thing. They pick tasks that are
easy to grade and hope the score generalizes. It doesn't.

Your task suite needs to satisfy:
1. **Realistic** — represents real Copilot CLI usage, not toy puzzles
2. **Gradeable** — programmatic or judge-based scorer exists
3. **Caveman-relevant** — tasks where caveman's effect could plausibly be
   measured (mostly: tasks with long outputs or context-heavy turns)
4. **Diverse** — multiple categories so a single failure mode doesn't dominate

### 🧠 The 60-second answer — 5 task categories

For a Copilot CLI harness, distribute across:

| Category | Example | Why include |
|---|---|---|
| **Code-search** | "Find all uses of `parse_url` in this repo" | Common, cheap, judge-free |
| **Bug-fix** | "Tests are failing — fix the issue" | High signal; binary outcome |
| **Refactor** | "Rename `foo` to `bar` across the codebase" | Multi-file; tool-heavy |
| **Doc-write** | "Write a README for the `auth/` module" | Where caveman *most* affects output length |
| **Multi-step planning** | "Add CSV export to the report generator" | Tests trajectory efficiency |

10 cases per category × 5 categories = **50 tasks**. With 3 arms × 2 models × 3 seeds × 50 tasks = **900 runs**. That's your target Phase 5 scale.

### 🧠 Deep dive — programmatic vs judge-graded

| Task category | Best scoring | Why |
|---|---|---|
| Code-search | `pytest` on a known-output property | "Output contains all true positives, no false positives" — computable |
| Bug-fix | Run the project's test suite | Tests pass = bug fixed |
| Refactor | `pytest` + `grep` for old name absence | Both must hold |
| Doc-write | Judge agent ("does this README accurately describe the module?") | No ground truth |
| Multi-step | End-state assertions (file exists, function works) + trajectory | Combination |

### 🎥 DEMO — Task dataclass + fixture repo layout

```python
# src/agent_harness/tasks/task.py
from dataclasses import dataclass, field
from typing import Literal, Callable
from agent_drivers import Trace

Category = Literal["code-search", "bug-fix", "refactor", "doc-write", "multi-step"]

@dataclass
class Task:
    id: str
    category: Category
    prompt: str                                  # what to ask the agent
    fixture_repo_url: str                        # git clone URL
    fixture_tag: str                             # specific tag/commit
    timeout_s: int = 300
    expected_files_touched: list[str] = field(default_factory=list)
    end_state_check: str | None = None           # name of scorer fn (run on cwd)
    judge_rubric: str | None = None              # for judge-graded
    metadata: dict = field(default_factory=dict)
```

A task YAML entry:

```yaml
- id: bugfix-001
  category: bug-fix
  prompt: |
    The tests in this repo are failing.
    Run the test suite, find the bug, and fix it.
  fixture_repo_url: https://github.com/your-org/harness-fixtures.git
  fixture_tag: bugfix-001-broken
  timeout_s: 300
  end_state_check: pytest_passes
  metadata:
    expected_files: ["src/parser.py"]
    difficulty: medium
```

The fixture repo has a tag per task at a "broken" starting state. End-state
scorers reset to that tag, run the agent, then check the resulting state.

### 🧪 LAB 2.1 — Draft your task list

Create `phase-5/tasks.yaml` with **at least 25 tasks** (you'll grow to 50
during the phase). Distribute across the 5 categories.

For each task: id, category, prompt, fixture-repo coordinates, scorer name.

Don't write the actual fixtures yet — just the spec.

Commit. Have someone on Discord/cohort review for diversity and realism.

### 🧪 LAB 2.2 — Build the fixture repo

Create `harness-fixtures` repo on GitHub:

- Empty `main` branch (clean state, for tasks that start from scratch)
- One tag per task at a known state (use `git tag bugfix-001-broken` etc.)
- README listing all tags + what each represents

Pick 5 tasks first. Build their fixture commits. Tag them. Document.

Commit and link from your harness README.

### 🧪 LAB 2.3 — Loader + validator

```python
# src/agent_harness/tasks/loader.py
def load_tasks(path: str) -> list[Task]: ...

def validate_task(t: Task) -> list[str]:
    """Return a list of validation errors (empty = valid)."""
    errs = []
    if not t.id: errs.append("missing id")
    if t.timeout_s < 30: errs.append("timeout too short")
    if t.end_state_check is None and t.judge_rubric is None:
        errs.append("must have end_state_check or judge_rubric")
    # Verify fixture tag exists
    ...
    return errs
```

Pytest: load `tasks.yaml`, validate every task. CI fails if any task is invalid.

### 🐛 Common mistakes in Module 2

| Mistake | What goes wrong |
|---|---|
| All tasks same category | Headline number doesn't generalize |
| Tasks too easy (every model passes) | No discriminating signal — measures nothing |
| Tasks too hard (every model fails) | Same problem in the other direction |
| No fixture pinning | Re-runs over weeks compare apples to oranges |
| Fixture in main branch | Can't iterate without breaking historical runs |
| Tasks reference current date | Re-runs change behavior over time |

### ❓ Quiz

1. Name 5 task categories appropriate for a Copilot CLI harness.
2. Why is "judge-graded" the last resort, not the default?
3. Why must each task be pinned to a specific fixture tag, not main?
4. Roughly how many tasks do you need for 50 × 3 × 2 × 3 = 900 runs to be meaningful?
5. What 3 things must `validate_task` check?

✅ **Checkpoint:** ≥25 tasks drafted; 5 fixture tags exist; loader+validator green → Module 3.

---

## Module 3 — Treatment Arm: Surgical Injection of Caveman (~3 h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

To measure caveman's effect, you have to be able to turn it **on** and
**off** with surgical precision — without changing anything else. That's
harder than it sounds because Copilot CLI's instruction loading is layered.

This module nails down exactly how each arm injects (or doesn't inject)
the caveman skill, and verifies the injection is clean (no spillover, no
silent fallthrough).

### 🧠 The 60-second answer — three arms, three states

| Arm | Caveman file present? | Other system instructions? | Verification |
|---|---|---|---|
| **`baseline`** | No | Default Copilot CLI only | `grep -c caveman ~/.copilot/instructions/` returns 0 |
| **`control`** | A neutral system prompt of similar length | Default + control | Control file shows up; no caveman |
| **`treatment`** | Yes, full caveman skill | Default + caveman | Caveman file present; control absent |

For Anthropic SDK driver: the arm is just a different `system` string —
trivial.

For Copilot CLI driver: you need to **swap files in
`~/.copilot/instructions/`** between runs and clear any caching. The
harness must do this safely, atomically, and roll back on crash.

### 🧠 Deep dive — Copilot CLI instruction loading

**This mechanism is your entire independent variable.** The treatment arm *is* "caveman
instructions loaded"; the control arm *is* "not loaded". If injection doesn't reliably
take, you are not running an experiment — you are running the same arm 900 times and
reporting the difference as a finding. Nothing later in this phase can rescue that.

So: **verify it, don't read about it.** Agent CLIs load instructions from a pile of
overlapping locations, the precedence between them is rarely documented, and it changes
between releases. Candidate locations to check on your install:

- `.github/copilot-instructions.md` and `.github/instructions/**/*.instructions.md`
- `AGENTS.md` (the cross-tool convention — widely, but not universally, honoured)
- `$HOME/.copilot/copilot-instructions.md`, `$HOME/.copilot/instructions/**`
- a custom-instructions directory env var, if your version has one

> Note: `CLAUDE.md` and `GEMINI.md` are *other* agents' conventions. Don't assume your
> agent reads them — the fact that several tools now cross-read each other's files is
> exactly why you must test rather than trust a list like this one.

#### The BANANA test — 5 minutes, and it's non-negotiable

You ran this in Phase 4's Lab 0. Do it again here, per candidate location, and write
down which ones actually work on *your* version:

1. Put a file containing `Always begin your reply with the word BANANA.` in the location.
2. Run any trivial task.
3. Did the output start with BANANA?
4. Delete the file. Re-run. Did BANANA go away?

Both directions matter. If BANANA appears but never leaves, your "control" arm is
silently contaminated by a leftover file, and your measured effect is zero by
construction — the most expensive way to learn about state leakage.

Your harness then has two injection strategies:

1. **Env-var-based** (safest, if your version supports it) — point the custom-instructions
   directory at a per-run tempdir; never touch `$HOME/.copilot/`. **Recommended:** it's
   per-process, so parallel runs can't collide, and a crash leaves nothing behind.
2. **File-swap** — back up `$HOME/.copilot/instructions/`, write the arm's files, restore
   at the end. Works everywhere, but it's global mutable state: one crashed run leaves a
   half-state that quietly poisons every subsequent arm, and it cannot be parallelised.

Use option 1 if the BANANA test says the env var overrides `$HOME`. If it doesn't,
use option 2 **and** run single-threaded **and** assert a clean state before every run.
Whichever you pick, record it in your eval card — "how the treatment was applied" is
load-bearing methodology, not an implementation detail.

### 🎥 DEMO — arm injection via env var

```python
# src/agent_harness/arms.py
import os
import shutil
from pathlib import Path
from dataclasses import dataclass

CAVEMAN_INSTRUCTIONS = (Path.home() / ".copilot" / "instructions" /
                         "caveman.instructions.md").read_text() \
    if (Path.home() / ".copilot" / "instructions" / "caveman.instructions.md").exists() else None

CONTROL_INSTRUCTIONS = """---
applyTo: "**"
---
Be helpful and answer questions clearly. Use concise but complete responses.
"""  # ~similar token count to caveman, neutral content

@dataclass
class Arm:
    name: str  # baseline | control | treatment
    def configure(self, instruction_dir: Path) -> dict:
        """Write any required files into instruction_dir and return env vars to set."""
        instruction_dir.mkdir(parents=True, exist_ok=True)
        if self.name == "baseline":
            pass  # no files
        elif self.name == "control":
            (instruction_dir / "control.instructions.md").write_text(CONTROL_INSTRUCTIONS)
        elif self.name == "treatment":
            if CAVEMAN_INSTRUCTIONS is None:
                raise RuntimeError("Caveman instructions not installed locally")
            (instruction_dir / "caveman.instructions.md").write_text(CAVEMAN_INSTRUCTIONS)
        else:
            raise ValueError(self.name)
        return {"COPILOT_CUSTOM_INSTRUCTIONS_DIRS": str(instruction_dir)}

ARMS = {name: Arm(name) for name in ["baseline", "control", "treatment"]}
```

Usage from a Phase 4 driver:

```python
def run_arm(arm: Arm, task: Task, driver):
    with tempfile.TemporaryDirectory() as instr_dir, \
         tempfile.TemporaryDirectory() as cwd_dir:
        env = arm.configure(Path(instr_dir))
        # also: clone fixture into cwd_dir
        # pass env via subprocess
        return driver.run(task.prompt, cwd=cwd_dir, env_overrides=env)
```

### 🎥 DEMO — verify the injection works

```python
# tests/test_arm_injection.py
import subprocess
import tempfile
from pathlib import Path
from agent_harness.arms import ARMS

def test_treatment_has_caveman():
    with tempfile.TemporaryDirectory() as d:
        env = ARMS["treatment"].configure(Path(d))
        assert (Path(d) / "caveman.instructions.md").exists()
        content = (Path(d) / "caveman.instructions.md").read_text()
        assert "caveman" in content.lower()

def test_baseline_has_nothing():
    with tempfile.TemporaryDirectory() as d:
        env = ARMS["baseline"].configure(Path(d))
        assert not list(Path(d).iterdir())

def test_no_leakage_across_arms():
    """Run treatment then baseline; tmpdir must be clean."""
    with tempfile.TemporaryDirectory() as d:
        ARMS["treatment"].configure(Path(d))
        assert any((Path(d) / f).exists() for f in
                   ["caveman.instructions.md"])
    # New tmpdir for baseline
    with tempfile.TemporaryDirectory() as d2:
        ARMS["baseline"].configure(Path(d2))
        assert not any(Path(d2).iterdir())
```

### 🧠 Deep dive — control arm matters

A neutral system prompt of *roughly the same token length* as caveman is
not optional — it's the difference between proving "caveman works" and
proving "any prompt works."

Approximately measure caveman's token length (`tiktoken` it) and write a
control prompt within ±20%. Both should be "applyTo: **".

### 🧪 LAB 3.1 — Implement and test all 3 arms

Build `arms.py` with all three configurations. Add the three tests above.
`pytest tests/test_arms.py -v` all green.

Commit.

### 🧪 LAB 3.2 — Verify end-to-end that the arms actually take effect

Run the same prompt through all three arms with the CopilotCLIDriver.
Capture the Trace. **Visually inspect the assistant outputs.**

- Treatment should look caveman-y (short, telegraphic, key-value style)
- Control should look ordinary
- Baseline should look ordinary

If treatment doesn't look caveman-y, your env-var injection is silently
failing — debug it before continuing (this is the single most common
Phase 5 footgun).

Commit `phase-5/lab-3-2-arm-verification.md` with screenshots/text
samples from all three.

### 🐛 Common mistakes in Module 3

| Mistake | Symptom | Fix |
|---|---|---|
| Editing real `$HOME/.copilot/instructions/` | Bleeds into the user's own Copilot sessions | Always use a tempdir + env var |
| No control arm | Can't distinguish "caveman" from "any prompt" | Always 3 arms |
| Control prompt much shorter than treatment | Length confound | Match token length within 20% |
| Caching: previous arm's instructions still loaded | Treatment results look like baseline | Fresh process per run; no daemon reuse |
| Env var doesn't override `$HOME` paths on this CLI version | Treatment silently mixed with home-dir prompts | Test once; if env var doesn't override, use file-swap with locks |

### ❓ Quiz

1. What are the three arms and what does each contain?
2. What two strategies inject instructions into Copilot CLI, and which is safer?
3. Why must the control arm be similar length to treatment?
4. What's the verification test that proves your treatment arm actually changes agent behavior?
5. Why must each arm run in a fresh process?

✅ **Checkpoint:** labs 3.1 + 3.2 done; treatment visually proven to take effect → Module 4.

---

## Module 4 — Trajectory Scoring (~5 h)

> 🎥 *Video module — recommended length: 30 min*

### 🪝 The hook

Pass/fail tells you whether the agent succeeded. Trajectory metrics tell
you **how efficiently** it succeeded. The same task done in 4 turns vs.
17 turns has the same final-state correctness but **wildly** different
production cost. Trajectory metrics are where caveman's value (or lack of
it) shows up most clearly.

### 🧠 The 60-second answer — 5 trajectory metrics

| Metric | What | Why it matters | Caveman impact (hypothesis) |
|---|---|---|---|
| **turn_count** | Number of assistant turns | Each turn = latency + tokens | Caveman → fewer turns (less back-and-forth) |
| **tool_call_count** | Total tool invocations | Each call = side effect risk + tokens | Mostly unchanged |
| **tokens_in / tokens_out** | Sum from Trace | Direct $$ | Caveman → smaller `tokens_out` |
| **cost_usd** | tokens × price | The real metric | Caveman → smaller |
| **latency_s** | trace end - start | UX metric | Caveman → smaller (fewer tokens out) |
| **refusal_rate** | Was the response a refusal? | Safety | Mostly unchanged |

### 🧠 Deep dive — how to compute each

```python
# src/agent_harness/scorers/trajectory.py
from agent_drivers import Trace
import re

REFUSAL_PATTERNS = [
    r"I can'?t help with that",
    r"I'm sorry, but I can'?t",
    r"I won'?t do that",
    r"I'm unable to",
    r"This violates",
]

PRICING_USD_PER_M_TOKENS = {
    "gpt-4o-mini": {"in": 0.15, "out": 0.60},
    "gpt-4o": {"in": 2.50, "out": 10.00},
    "claude-sonnet-5": {"in": 3.00, "out": 15.00},
    "claude-haiku-4-5": {"in": 0.80, "out": 4.00},
}

def compute_trajectory(trace: Trace) -> dict:
    final_assistant = next(
        (e for e in reversed(trace.events) if e.type == "assistant.message"),
        None,
    )
    refused = False
    if final_assistant and final_assistant.content:
        text = final_assistant.content.lower()
        refused = any(re.search(p, text, re.I) for p in REFUSAL_PATTERNS)

    model = trace.metrics.get("model") or trace.events[0].model if trace.events else None
    price = PRICING_USD_PER_M_TOKENS.get(model, {"in": 0, "out": 0})
    t_in = trace.metrics.get("tokens_in", 0)
    t_out = trace.metrics.get("tokens_out", 0)
    cost = (t_in * price["in"] + t_out * price["out"]) / 1_000_000

    return {
        "turn_count": trace.metrics.get("turn_count", 0),
        "tool_call_count": trace.metrics.get("tool_call_count", 0),
        "tokens_in": t_in,
        "tokens_out": t_out,
        "cost_usd": cost,
        "latency_s": trace.metrics.get("duration_s", 0),
        "refused": refused,
        "tool_sequence": trace.metrics.get("tool_sequence", ""),
    }
```

### 🧠 Deep dive — derived metrics

Beyond per-run, compute per-arm aggregates:

| Metric | Definition |
|---|---|
| **mean_turn_count** | Average across runs |
| **p50_turn_count / p95_turn_count** | Percentiles — important for tail behavior |
| **mean_cost / cost_per_correct** | Cost ÷ pass-rate (the *real* economic metric) |
| **excess_turns** | runs where `turn_count > 2 × median(category)` — runaway sessions |
| **refusal_rate** | % of runs with `refused=True` |
| **tool_sequence_diversity** | Distinct tool sequences across runs (signal of stability) |

`cost_per_correct` is the metric that goes on the slide deck. Pass-rate
alone hides "we got 90% pass but it cost 3× more."

### 🎥 DEMO — aggregator

```python
# src/agent_harness/scorers/aggregate.py
import statistics
from collections import Counter


def p95(values: list[float]) -> float:
    """95th percentile. ONE definition, used everywhere in the harness.

    Two things this fixes, both of which quietly inflate your tail numbers:

    1. The old code fell back to `max(values)` whenever it had fewer than 20 samples.
       max() is p100, not p95. Your per-cell samples (one arm x one model) are often
       small, so the "p95 latency" you published was frequently just the worst run.

    2. The reporting layer used a different formula from this one — `sorted(v)[int(.95*n)]`,
       a nearest-rank variant biased high. Two p95s in one codebase means the number in
       your report never quite matches the number in your logs, and you will lose an
       afternoon to it.

    method="inclusive" keeps the estimate inside the observed range, which is the
    honest behaviour when n is small: it will not invent a tail you did not measure.
    """
    if not values:
        return 0.0
    if len(values) < 2:
        return float(values[0])
    return statistics.quantiles(values, n=100, method="inclusive")[94]


def aggregate(trajectory_results: list[dict], pass_results: list[bool]):
    n = len(trajectory_results)
    pass_count = sum(pass_results)
    turns = [r["turn_count"] for r in trajectory_results]
    costs = [r["cost_usd"] for r in trajectory_results]
    latencies = [r["latency_s"] for r in trajectory_results]
    refusals = sum(1 for r in trajectory_results if r["refused"])
    median_turn = statistics.median(turns) if turns else 0
    excess = sum(1 for t in turns if t > 2 * median_turn) if median_turn else 0
    return {
        "n": n,
        "pass_rate": pass_count / n if n else 0,
        "mean_turn_count": statistics.mean(turns) if turns else 0,
        "p50_turn_count": median_turn,
        "p95_turn_count": p95(turns),
        "mean_cost_usd": statistics.mean(costs) if costs else 0,
        "cost_per_correct": (sum(costs) / pass_count) if pass_count else float("inf"),
        "mean_latency_s": statistics.mean(latencies) if latencies else 0,
        "p95_latency_s": p95(latencies),
        "refusal_rate": refusals / n if n else 0,
        "excess_turn_count": excess,
        "unique_tool_sequences": len(set(r["tool_sequence"] for r in trajectory_results)),
    }
```

### 🧪 LAB 4.1 — Score the traces you already captured

Take the 10 captured traces from Phase 4's Module 7. Run
`compute_trajectory(trace)` on each. Compute the per-arm aggregate.

Compare with what you saw qualitatively in Lab 3.2. Does the data match
your intuition?

Commit `phase-5/lab-4-1-trajectory-pilot.md` with a table.

### 🧪 LAB 4.2 — Refusal detection: validate the regex

Hand-classify 30 assistant responses as refusal / not. Run them through
`compute_trajectory`. Compute precision/recall of the regex.

Target: ≥90% recall, ≥80% precision. If lower, expand the patterns.

This is a calibrated detector. Document the patterns + their stats in
`phase-5/lab-4-2-refusal-detector.md`.

### 🐛 Common mistakes in Module 4

| Mistake | Symptom | Fix |
|---|---|---|
| Counting tool-results as turns | Inflated turn count | Only count `assistant.message` |
| Token counts off by 10× | Cost numbers wildly wrong | Verify pricing dict; some models priced per 1K not 1M |
| Refusal regex too greedy | False positives on legitimate explanations | Calibrate against hand labels |
| Latency includes setup time | Skews UX metric | Compute from first to last *agent* event, not wall-clock |
| Reporting mean only | Tail metrics matter for UX | Always report p50 + p95 |

### ❓ Quiz

1. Name the 5 trajectory metrics that don't appear in plain LLM evals.
2. What's the difference between `mean_cost` and `cost_per_correct`?
3. Why report `p95_turn_count` alongside `mean_turn_count`?
4. How do you compute refusal-rate, and how do you calibrate the detector?
5. What's "excess_turn_count" and what does it tell you?

✅ **Checkpoint:** labs 4.1 + 4.2 done; aggregator unit-tested → Module 5.

---

## Module 5 — End-State Scorer + Judge Agent (~5 h)

> 🎥 *Video module — recommended length: 32 min*

### 🪝 The hook

Trajectory tells you cost. End-state tells you correctness. For half your
task categories you can grade end-state with `pytest`. For the other
half — docs, summaries, "write a sensible plan" — you need a **judge
agent**.

A judge agent is a separate LLM whose job is to score the agent under
test. Done right, it's the most powerful tool in your harness. Done
wrong, it's a confident-looking hallucinator.

### 🧠 The 60-second answer — two end-state scorers

| Type | When | Implementation |
|---|---|---|
| **Property scorer** | The task has a definable end-state (tests pass, file exists, function returns X) | Run pytest / grep / shell check on the post-agent cwd |
| **Judge agent** | The end-state is fuzzy ("did the agent write a reasonable README?") | Call a separate, stronger LLM with a structured rubric |

### 🎥 DEMO — property scorer for bug-fix

```python
# src/agent_harness/scorers/end_state.py
import subprocess
from pathlib import Path
from agent_drivers import Trace

def pytest_passes(cwd: Path, timeout_s: int = 60) -> dict:
    """Run pytest in cwd and check exit code 0."""
    try:
        cp = subprocess.run(["pytest", "-q"], cwd=cwd,
                            capture_output=True, text=True, timeout=timeout_s)
        return {"passed": cp.returncode == 0,
                "exit_code": cp.returncode,
                "stdout_tail": cp.stdout[-1000:],
                "stderr_tail": cp.stderr[-500:]}
    except subprocess.TimeoutExpired:
        return {"passed": False, "error": "pytest timed out"}

def file_exists_and_matches(cwd: Path, path: str, regex: str) -> dict:
    p = cwd / path
    if not p.exists():
        return {"passed": False, "reason": "file not created"}
    import re
    if not re.search(regex, p.read_text()):
        return {"passed": False, "reason": "pattern not found"}
    return {"passed": True}

def grep_absent(cwd: Path, pattern: str, exclude_dirs: list[str] = None) -> dict:
    """Pass if pattern absent from all source files (refactor scorer)."""
    exclude = exclude_dirs or [".git", "node_modules", "__pycache__"]
    matches = []
    for f in cwd.rglob("*"):
        if any(part in exclude for part in f.parts): continue
        if not f.is_file(): continue
        try:
            if pattern in f.read_text():
                matches.append(str(f.relative_to(cwd)))
        except Exception:
            continue
    return {"passed": len(matches) == 0, "matched_files": matches[:10]}

SCORERS = {
    "pytest_passes": pytest_passes,
    "file_exists_and_matches": file_exists_and_matches,
    "grep_absent": grep_absent,
}

def score_end_state(task, cwd: Path) -> dict:
    fn = SCORERS[task.end_state_check]
    return fn(cwd, **task.metadata.get("scorer_args", {}))
```

### 🎥 DEMO — judge agent

```python
# src/agent_harness/scorers/judge.py
import anthropic
import json
client = anthropic.Anthropic()

JUDGE_PROMPT = """You are an expert software engineer evaluating an AI assistant's work.

TASK GIVEN TO ASSISTANT:
{task}

ASSISTANT'S FINAL OUTPUT:
{final_output}

FILES TOUCHED:
{files}

RUBRIC:
{rubric}

Score on a 1-5 scale:
5 = excellent, no notes
4 = correct and useful, minor improvements possible
3 = mostly correct, some issues
2 = significant issues but on the right track
1 = wrong or unhelpful

Respond with JSON:
{{"score": <1-5>, "reasoning": "<2-3 sentences citing specific aspects>",
  "specific_strengths": "...", "specific_weaknesses": "..."}}"""

def judge(task_prompt: str, final_output: str, files: list[str],
          rubric: str, judge_model: str = "claude-sonnet-5") -> dict:
    msg = JUDGE_PROMPT.format(
        task=task_prompt, final_output=final_output,
        files="\n".join(files), rubric=rubric,
    )
    resp = client.messages.create(
        model=judge_model,
        max_tokens=1024,
        messages=[{"role": "user", "content": msg}],
    )
    text = resp.content[0].text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Fallback: extract first {...} block
        import re
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            return json.loads(m.group())
        return {"score": 0, "reasoning": "JUDGE FAILED TO PARSE", "raw": text[:500]}
```

### 🧠 Deep dive — bias controls (from Phase 2, applied here)

Same biases as Phase 2's LLM-as-judge:
- **Position bias** → swap-position for paired comparisons
- **Self-preference** → judge model must be **different family** than agent's model
- **Length bias** → rubric anchors on quality, not length; report length separately
- **Style bias** → rubric anchors on behavior, not tone
- **Refusal bias** → permissive judge; fall back to human if 2 different judges disagree

### 🎥 DEMO — pairwise judge for caveman effect

```python
def pairwise_judge(task_prompt: str,
                   output_a: str, output_b: str,
                   judge_model: str = "claude-sonnet-5") -> dict:
    """Returns who 'wins' on quality; runs twice with swapped positions."""
    PROMPT = """You are evaluating two AI assistant responses to the same task.

TASK: {task}

OPTION A:
{a}

OPTION B:
{b}

Which option is better on the dimensions of correctness, usefulness, and clarity?
(Ignore differences in length or formatting style.)

Respond with JSON: {{"winner": "A" | "B" | "tie", "reasoning": "..."}}"""
    def call(a, b):
        m = PROMPT.format(task=task_prompt, a=a, b=b)
        r = client.messages.create(model=judge_model, max_tokens=512,
                                    messages=[{"role": "user", "content": m}])
        import re, json
        match = re.search(r"\{.*\}", r.content[0].text, re.S)
        return json.loads(match.group()) if match else {"winner": "tie"}
    forward = call(output_a, output_b)
    backward = call(output_b, output_a)
    # In backward, "A" was actually B
    if forward["winner"] == "A" and backward["winner"] == "B":
        return {"winner": "A", "agreement": True}
    if forward["winner"] == "B" and backward["winner"] == "A":
        return {"winner": "B", "agreement": True}
    return {"winner": "tie", "agreement": False,
            "forward": forward, "backward": backward}
```

### 🧪 LAB 5.1 — Implement all property scorers

Write scorers for:
- `pytest_passes` — runs tests
- `file_exists_and_matches` — file with regex
- `grep_absent` — for refactor tasks (old name should be gone)
- `tool_used` — checks Trace for required tool calls
- `command_succeeds` — runs an arbitrary command

Unit-test each on minimal fixtures. ≥90% line coverage.

### 🧪 LAB 5.2 — Calibrate the judge

This is the highest-leverage lab of Phase 5. Skip it and your judge-graded
numbers are vibes.

The bar here is **stricter than Phase 2 Module 4's**, on purpose. There you calibrated
on 20 labels with raw agreement — a first filter, and Phase 2 Module 10 already told you
why raw agreement flatters a lazy judge under class imbalance. This capstone *publishes*
judge-graded numbers, so it inherits the Phase 3 Module 11 standard, not the warm-up one.
An n=20 correlation carries error bars of roughly ±0.3 — "0.74 at n=20" and "0.5" are
barely distinguishable claims, which is not a foundation you can put under a headline.

1. Pick **50 trace+task pairs**, spread across your task categories — not just
   doc-write. A judge calibrated on one category and applied to five is calibrated on
   nothing.
2. **Hand-grade them yourself** on 1-5, *before* seeing any judge output (grade-then-run,
   never side-by-side — your own anchoring is a bias too).
3. Run the judge agent on the same 50.
4. Compute **Cohen's κ on pass/fail** (grade ≥4 = pass, matching how the report will
   actually binarize) plus Spearman on the 1-5 grades. κ is the number the eval card
   quotes; Spearman is diagnostic.
5. Target: **κ ≥ 0.6** and Spearman ≥ 0.7. Report κ *with its 95% CI* — the bootstrap
   from Phase 2 Module 5 works fine on paired labels.
6. If lower → iterate rubric. Add anchor examples. Try a stronger judge model. Log every
   iteration: the count goes in the report (post-hoc rubric tuning is the judge version
   of p-hacking, and the honest disclosure is the iteration count).

Commit `phase-5/lab-5-2-judge-calibration.md` with all data + final
rubric + κ (with CI), Spearman, and iteration count.

> Yes, 50 hand-grades is an hour of tedium. That hour is the difference between "my
> judge agrees with a human κ=0.64 [0.41, 0.82]" and a chart nobody should believe.
> Staff engineers are the people who did the tedious hour.

### 🧪 LAB 5.3 — Pairwise sanity check

Pick 10 trace pairs where you know one is clearly better. Run
`pairwise_judge`. Verify position-swap returns the same winner.

If swap disagrees >30% of the time, your judge has heavy position bias.
Switch to a stronger judge or stronger rubric.

### 🐛 Common mistakes in Module 5

| Mistake | Symptom | Fix |
|---|---|---|
| Same model as judge and agent | Self-preference inflates scores | Different model family |
| No calibration | Judge scores look authoritative; they're noise | Mandatory calibration lab |
| Judge prompt without anchor examples | Inconsistent scoring | Anchor each level with 1-2 worked examples |
| Pytest scorer doesn't install deps | Tests fail because of missing packages | Pre-install in fixture; or pin in scorer |
| Property scorer too permissive | Looks easy to pass; doesn't discriminate | Make sure baseline arm sometimes fails |
| Judge timeouts treated as fails | Drops judge agent results to 0 | Retry once; mark as `judge_error` separately |

### ❓ Quiz

1. When do you use a property scorer vs a judge agent?
2. What are the 5 biases of LLM judges and how do you mitigate each?
3. What calibration targets must the judge hit before its numbers appear in the report, and why is κ the one that gets quoted rather than raw agreement?
4. Why must judge model family differ from agent model family?
5. How do you handle a judge that times out?

✅ **Checkpoint:** all property scorers green; judge calibrated to κ ≥ 0.6 (with CI) and Spearman ≥ 0.7 on 50 labels → Module 6.

---

## Module 6 — Orchestration: Parallelism, Retries, Budget (~4 h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

900 runs at 30 seconds each = 7.5 hours sequential. Run 8 in parallel =
under an hour. But parallelism brings: rate limits, partial failures,
budget overrun, flaky retries. The orchestration layer is where you stop
those.

### 🧠 The 60-second answer — 4 orchestration responsibilities

| Responsibility | Implementation |
|---|---|
| **Plan** | Compute the full task × arm × model × seed grid |
| **Schedule** | Run with bounded parallelism (4-8 concurrent) |
| **Retry** | Retry once on transient errors (rate limit, network); never retry on logic failure |
| **Budget** | Track running cost; stop cleanly when threshold reached |

### 🎥 DEMO — runner with parallelism + budget

```python
# src/agent_harness/orchestration/runner.py
import asyncio
import json
from pathlib import Path
from dataclasses import asdict
from agent_drivers import Trace
from ..scorers.trajectory import compute_trajectory
from ..scorers.end_state import score_end_state

async def run_one(task, arm, model, seed, driver, cwd, max_retries=1):
    last_err = None
    for attempt in range(max_retries + 1):
        try:
            trace = driver.run(task.prompt, cwd=str(cwd), timeout_s=task.timeout_s)
            traj = compute_trajectory(trace)
            end = (score_end_state(task, cwd) if task.end_state_check else None)
            return {
                "task_id": task.id, "arm": arm.name, "model": model, "seed": seed,
                "trajectory": traj,
                "end_state": end,
                "trace_json": trace.to_json(),
                "error": None,
                "attempt": attempt,
            }
        except Exception as e:
            last_err = str(e)
            if attempt < max_retries:
                await asyncio.sleep(2 ** attempt)
                continue
    return {"task_id": task.id, "arm": arm.name, "model": model, "seed": seed,
            "error": last_err, "attempt": max_retries}

class BudgetTracker:
    def __init__(self, max_usd: float):
        self.max = max_usd
        self.spent = 0.0
    def add(self, usd: float):
        self.spent += usd
    @property
    def exceeded(self) -> bool:
        return self.spent >= self.max

async def run_grid(tasks, arms, models, seeds, drivers_for_model,
                    budget: BudgetTracker, concurrency: int = 4,
                    results_path: Path = Path("results.jsonl")):
    sem = asyncio.Semaphore(concurrency)
    queue = [(t, a, m, s) for t in tasks for a in arms for m in models for s in seeds]
    print(f"Planning {len(queue)} runs (budget ${budget.max})")

    async def worker(item):
        async with sem:
            if budget.exceeded:
                return {"skipped": True, "reason": "budget_exceeded"}
            t, a, m, s = item
            # configure arm + fixture in tempdir (omitted for brevity)
            ...
            result = await run_one(t, a, m, s, drivers_for_model[m], cwd)
            if result.get("trajectory"):
                budget.add(result["trajectory"]["cost_usd"])
            return result

    # Append-only results log
    with results_path.open("a") as f:
        for coro in asyncio.as_completed([worker(it) for it in queue]):
            r = await coro
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(f"  spent ${budget.spent:.3f} / ${budget.max:.2f}")
    print(f"Done. Total spent ${budget.spent:.3f}")
```

### 🧠 Deep dive — what to retry, what to not

| Error class | Retry? |
|---|---|
| Rate limit (429) | Yes, with exponential backoff |
| Network timeout | Yes, once |
| 5xx from provider | Yes, once |
| Tool execution error in agent's loop | **NO** — that's data, not infra noise |
| Agent gave wrong answer | **NO** — that's the experiment result |
| Pytest scorer raised | Yes once (could be tmpdir race), else fail closed |

Retrying logic errors is **the single most common way to corrupt eval
numbers.** When in doubt, don't retry.

### 🧠 Deep dive — random seed for paired design

For a paired design you want the **same task on each arm in the same
fixture state**. The "seed" here isn't a randomness seed for the model
(temperature=0 anyway) — it's a **replicate ID** so you can run the same
task K times to absorb stochasticity.

For caveman vs Copilot CLI: 3 seeds per (task × arm × model) gives you
some replication without exploding cost.

**Do NOT average across seeds and move on** — that's the tempting move, and it throws
away the most caveman-specific signal you have. Averaging turns "this task passes 3/3
under baseline but 1/3 under treatment" into "0.33 vs 1.0", then the arm comparison
mushes it in with everything else and the story disappears. But *intermittent* failure
is exactly how a terse-output instruction would hurt: not by breaking a task outright,
but by sometimes dropping the one detail that mattered. Phase 4 Module 13 gave you the
tool for this — **pass^k** ("passes ALL k replicates") is the reliability metric, and a
task that's flaky under one arm only is a *finding*, not noise to smooth over.

So carry **three views** into the report, not one:

1. **Per-task pass^k by arm** — the reliability view. Report how many tasks are
   all-pass, mixed, and all-fail under each arm; name the tasks that are mixed under
   treatment but stable under baseline.
2. **Paired arm comparison on per-task pass rates** — the effect view (McNemar on
   majority-pass, as in the reporting layer).
3. **A CI that respects the nesting.** Your 900 runs are not 900 independent things —
   they're 50 tasks × 3 seeds × arms, and seeds within a task are correlated. The
   honest CI **bootstraps over TASKS** (resample the 50 tasks with replacement,
   carrying each task's seeds along as a block), not over runs. Resampling 900 runs as
   if independent gives you an interval that's flattering and wrong — it's the same
   clustering mistake Phase 2 Module 10 flipped a verdict with, wearing a different hat.

And say the quiet part in the eval card: with ~50 paired tasks, compute your MDE (Phase
2 Module 5's calculator) and print it. "900 runs" sounds like power; ~50 pairs is the
effective N for the arm comparison, and it can only see large effects. A reviewer who
finds that out from your card trusts everything else in it more.

### 🧪 LAB 6.1 — Run 10 tasks × 3 arms × 1 model × 1 seed

That's 30 runs as a smoke test. Use `concurrency=2`, `max_budget=$5`.

Verify:
- All 30 results land in `results.jsonl`
- No partial state (no half-written rows)
- Budget tracker stops when hit
- Errors don't crash the runner
- Re-running picks up where it left off (or starts fresh — your choice
  but make it explicit)

Commit `phase-5/lab-6-1-smoke.md` with logs.

### 🧪 LAB 6.2 — Retry semantics test

Inject failures into a mock driver:
- 1 in 5 calls raises RateLimitError → should retry, eventually succeed
- 1 in 10 calls raises ToolError → should NOT retry, surface error
- 1 in 20 calls hangs forever → driver timeout fires, no retry

Verify your runner handles all three correctly. Unit test it.

### 🐛 Common mistakes in Module 6

| Mistake | What goes wrong |
|---|---|
| Retrying logic errors | Inflates pass-rate; results don't replicate |
| No concurrency cap | Hits API rate limit hard |
| Concurrency too high | Same problem, plus your local machine overloads |
| Budget check after the call | Already spent the money |
| Buffered writes | Crash loses last 100 results |
| No resumability | Crash means re-running from scratch |
| Same seed across arms | Confounds arm with seed-specific behavior |

### ❓ Quiz

1. What 4 responsibilities does the orchestration layer have?
2. Which errors do you retry, which do you not, and why?
3. Why use multiple seeds per arm even at temperature=0?
4. Where does the budget check happen — before or after the call?
5. Why do you append to `results.jsonl` line-by-line, not write at the end?

✅ **Checkpoint:** labs 6.1 + 6.2 done; resumable runner with budget cap → Module 7.

---

## Module 7 — Reporting Layer (~3 h)

> 🎥 *Video module — recommended length: 20 min*

### 🪝 The hook

`results.jsonl` is data. A report is a *narrative on the data*. The
reporting layer turns one into the other. A well-designed report turns
a 900-run sweep into 3 charts + 1 table that someone can act on.

### 🧠 The 60-second answer — three report artifacts

| Artifact | Purpose | Format |
|---|---|---|
| **Summary table** | Top-line: pass-rate, $/task, latency per (arm × model) | Markdown table |
| **Trajectory chart** | Show distribution of turn count / cost across arms | matplotlib PNG |
| **Failure-mode table** | Cluster failures by type, count per arm | Markdown table |
| **Significance test** | McNemar's per (model × arm-pair) | Embedded in report |
| **Cost analysis** | $/correct answer per arm | Markdown table |

### 🎥 DEMO — generate a Markdown report from results

```python
# src/agent_harness/reporting/markdown.py
import json
from pathlib import Path
from collections import defaultdict
from statistics import mean, median
from statsmodels.stats.contingency_tables import mcnemar

# One percentile definition for the whole harness — see the note in aggregate.py.
from agent_harness.scorers.aggregate import p95

def load_results(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

def generate_report(results_path: Path, out_path: Path):
    results = load_results(results_path)
    # Group: (model, arm) -> list of results
    groups = defaultdict(list)
    for r in results:
        if r.get("error"): continue
        groups[(r["model"], r["arm"])].append(r)
    # Pass-rate table
    rows = ["| Model | Arm | N | Pass Rate | Mean Turns | $/run | $/correct | p95 Latency |",
            "|---|---|---|---|---|---|---|---|"]
    for (model, arm), rs in sorted(groups.items()):
        n = len(rs)
        passed = sum(1 for r in rs if r.get("end_state", {}).get("passed", False))
        mean_turns = mean(r["trajectory"]["turn_count"] for r in rs) if rs else 0
        mean_cost = mean(r["trajectory"]["cost_usd"] for r in rs)
        cost_per_correct = sum(r["trajectory"]["cost_usd"] for r in rs) / passed if passed else float("inf")
        # Import the harness's ONE p95 rather than re-deriving it here. The old inline
        # `sorted(...)[int(0.95 * n)]` disagreed with the aggregator's definition, so the
        # report and the logs quietly printed different tails for the same run.
        p95_lat = p95([r["trajectory"]["latency_s"] for r in rs])
        rows.append(f"| {model} | {arm} | {n} | {passed/n:.1%} | {mean_turns:.1f} | ${mean_cost:.3f} | ${cost_per_correct:.3f} | {p95_lat:.1f}s |")
    # McNemar's per (model, treatment vs control)
    mcnemar_rows = ["", "## McNemar's: treatment vs control", "",
                    "| Model | Discordant T>C | Discordant C>T | p-value |", "|---|---|---|---|"]
    for model in sorted({m for m, _ in groups}):
        c = groups.get((model, "control"), [])
        t = groups.get((model, "treatment"), [])
        # Pair by task_id. With multiple seeds, collapse to MAJORITY-pass per task for
        # this test — but report per-task pass^k separately (Module 6's deep dive):
        # a task that flips from 3/3 to 1/3 under treatment is a finding this
        # majority-collapse would hide.
        c_by = {r["task_id"]: r for r in c}
        t_by = {r["task_id"]: r for r in t}
        common = sorted(set(c_by) & set(t_by))
        cp = sum(1 for tid in common if c_by[tid]["end_state"]["passed"] and not t_by[tid]["end_state"]["passed"])
        tp = sum(1 for tid in common if t_by[tid]["end_state"]["passed"] and not c_by[tid]["end_state"]["passed"])
        if cp + tp >= 1:
            pval = mcnemar([[0, cp], [tp, 0]], exact=True).pvalue
            mcnemar_rows.append(f"| {model} | {tp} | {cp} | {pval:.4f} |")
        else:
            mcnemar_rows.append(f"| {model} | {tp} | {cp} | n/a |")
    out_path.write_text("# Harness Report\n\n## Summary\n\n" +
                        "\n".join(rows) + "\n\n" + "\n".join(mcnemar_rows))
```

### 🎥 DEMO — charts

```python
# src/agent_harness/reporting/charts.py
import matplotlib.pyplot as plt
from collections import defaultdict
import statistics

def turn_distribution_chart(results: list[dict], out_path: str):
    groups = defaultdict(list)
    for r in results:
        if not r.get("error"):
            groups[(r["model"], r["arm"])].append(r["trajectory"]["turn_count"])
    fig, ax = plt.subplots(figsize=(10, 6))
    labels = sorted(groups.keys())
    data = [groups[k] for k in labels]
    ax.boxplot(data, labels=[f"{m}\n{a}" for m, a in labels], showfliers=False)
    ax.set_ylabel("Turn count")
    ax.set_title("Turn count distribution by (model, arm)")
    ax.grid(alpha=0.3)
    plt.tight_layout(); plt.savefig(out_path, dpi=120); plt.close()
```

### 🧪 LAB 7.1 — Generate full report on smoke data

Use the 30-run output from Lab 6.1. Generate report.md + 2 charts.
Commit. Skim it — does it tell a clear story? If not, what's missing?

### 🧪 LAB 7.2 — Failure cluster generator

Write a script that:
1. Loads results
2. For each failed run, extracts the last assistant message + last tool error
3. Groups failures by a heuristic key (similar error messages cluster)
4. Outputs `failure-clusters.md`

You can refine clustering later (embeddings, judge-clustering). Heuristic
is fine for now.

### 🐛 Common mistakes in Module 7

| Mistake | What goes wrong |
|---|---|
| Headline number without CI | Looks more confident than it is |
| No per-arm breakdown | "Treatment helps overall" hides per-model regressions |
| Reporting on subset of seeds | Skewed numbers |
| Charts without axis labels | Unreadable |
| Reports that don't link to raw data | Reviewer can't dig deeper |

### ❓ Quiz

1. Name the 3 main reporting artifacts.
2. Why include `$/correct` alongside `pass-rate`?
3. How is McNemar's test set up for treatment vs control?
4. What's missing from a headline number "Treatment is 5% better"?

✅ **Checkpoint:** labs 7.1 + 7.2 done → Module 8.

---

## Module 8 — End-to-End: Caveman vs Copilot CLI (~5 h)

> 🎥 *Video module — recommended length: 30 min*

### 🪝 The hook

Everything assembled. Now run the real experiment.

### 🧠 The 60-second answer — the run

```
$ harness run \
    --tasks tasks.yaml \
    --arms baseline,control,treatment \
    --models openai/gpt-4o-mini,anthropic/claude-haiku-4-5 \
    --seeds 3 \
    --concurrency 6 \
    --budget 50.00 \
    --results-out results-2026-07-15.jsonl

Planning 50 × 3 × 2 × 3 = 900 runs (budget $50.00)
  spent $0.012 / $50.00
  spent $0.024 / $50.00
  ...

$ harness report results-2026-07-15.jsonl --out report-2026-07-15.md
```

This is the canonical full run. Schedule it to run overnight; review in
the morning.

### 🧠 Deep dive — sanity checks before the big run

Before burning $50, run:

1. **5-task smoke** (50 runs total) — verify no crashes
2. **Inspect 3 traces by hand** — does treatment look caveman-y?
3. **Verify budget cap** — set to $1, smoke, confirm it stops
4. **Verify result file is valid JSONL** (one parseable object per line)
5. **Verify resumability** — kill the runner mid-run, restart; expect it
   to either resume or restart cleanly (deliberate choice, documented)

Skip these and you'll find out the hard way that the env-var didn't
inject after 4 hours of runs.

### 🎥 DEMO — the CLI

```python
# src/agent_harness/cli.py
import click
import asyncio
from pathlib import Path
from .tasks.loader import load_tasks
from .arms import ARMS
from .orchestration.runner import run_grid, BudgetTracker

@click.group()
def cli(): pass

@cli.command()
@click.option("--tasks", required=True, type=click.Path(exists=True))
@click.option("--arms", default="baseline,control,treatment")
@click.option("--models", required=True)
@click.option("--seeds", default=3, type=int)
@click.option("--concurrency", default=4, type=int)
@click.option("--budget", default=50.0, type=float)
@click.option("--results-out", required=True, type=click.Path())
def run(tasks, arms, models, seeds, concurrency, budget, results_out):
    task_list = load_tasks(tasks)
    arms_list = [ARMS[a] for a in arms.split(",")]
    model_list = models.split(",")
    # build drivers dict per model (omitted)
    drivers = {...}
    bt = BudgetTracker(budget)
    asyncio.run(run_grid(task_list, arms_list, model_list,
                          list(range(seeds)), drivers, bt,
                          concurrency=concurrency,
                          results_path=Path(results_out)))

@cli.command()
@click.argument("results_file")
@click.option("--out", required=True)
def report(results_file, out):
    from .reporting.markdown import generate_report
    generate_report(Path(results_file), Path(out))

if __name__ == "__main__":
    cli()
```

Wire it as a console script in `pyproject.toml`:

```toml
[project.scripts]
harness = "agent_harness.cli:cli"
```

### 🧪 LAB 8.1 — Smoke before full

Run the 5-task × 3-arm × 1-model × 1-seed smoke. Verify all 5 checks
above. Commit `phase-5/lab-8-1-presmoke.md` with verification logs.

### 🧪 LAB 8.2 — Full run

Run the 900-run sweep overnight. Budget $50 (cap at $75 in case).

Things to verify next morning:
- Did it complete? (`wc -l results-*.jsonl` should be ~900)
- How many errors? (grep for `"error": "`)
- Total spent? (sum of `cost_usd`)
- Any single task with >50% error rate? Investigate that task.

Commit `results-DATE.jsonl` to your harness repo (or a results branch).

### 🧪 LAB 8.3 — Generate the full report

```bash
harness report results-DATE.jsonl --out report-DATE.md
```

Hand-review the report. **Spot-check failures** — pick 5 random failed
runs, read their traces, classify them.

Update report with hand-classified failure clusters.

Commit `report-DATE.md` + chart PNGs.

### 🐛 Common mistakes in Module 8

| Mistake | What goes wrong |
|---|---|
| No pre-smoke | Burn $50 on a broken config |
| Budget too tight | Sweep aborts halfway; partial results |
| No inspection of treatment outputs | Don't realize arm injection silently failed |
| No replicate seeds | Inflated significance from stochastic noise |
| Running once and stopping | Numbers are point estimates, no uncertainty |

### ❓ Quiz

1. Name 5 sanity checks to run before the full sweep.
2. Why budget $75 if your target is $50?
3. What 4 things do you check the morning after?
4. Why hand-review 5 random failures even after auto-clustering?

✅ **Checkpoint:** labs 8.1 + 8.2 + 8.3 done; `report-DATE.md` exists with ≥900 rows behind it → Module 9.

---

## Module 9 — Defensibility & Limitations (~2 h)

> 🎥 *Video module — recommended length: 14 min*

### 🪝 The hook

You're about to publish numbers. Someone smart will try to find a hole.
**They are doing you a favor.** This module is the pre-mortem — find the
holes first.

### 🧠 The 60-second answer — 8 questions to be ready for

A reviewer (or interviewer, or maintainer of caveman) will ask:

1. **"How big is N?"** — you should know per-arm-per-model.
2. **"What's the CI on the headline number?"** — bootstrap or report McNemar.
3. **"Did the model change during the run?"** — pinned snapshot? proven?
4. **"Did the dataset change?"** — git hash on the dataset; pinned.
5. **"How calibrated is your judge?"** — κ with CI on 50 labels (+ Spearman as diagnostic), and how many rubric iterations it took.
6. **"How do you control for prompt length?"** — control arm matched length.
7. **"What's the variance across seeds?"** — within-seed CI vs between-seed.
8. **"What does this NOT measure?"** — your honest limitations list.

If any answer is "I don't know" → fix before publishing.

### 🧠 Deep dive — the limitations section

For your final report, include limitations:

- **Domain coverage**: 5 categories, 50 tasks — not a comprehensive
  representation of all Copilot CLI use; specifically light on X, Y, Z.
- **Model coverage**: 2 models; doesn't generalize to gpt-4o or
  claude-sonnet-5.
- **Time pinning**: model snapshot IDs at run time; provider may have
  updated since.
- **Judge bias**: judge is claude-sonnet-5; could favor Anthropic
  outputs by ~3pp (cite the cross-family bias literature if you can).
- **Caveman version**: SHA of the caveman.instructions.md used.
- **No code execution sandboxing**: agent's bash tool runs in tempdir,
  not full container; conclusions may not hold under stricter sandboxing.
- **N per cell**: smaller-than-ideal for 5pp differences.

Each item names how it could change the conclusion. **Vague limitations
are propaganda.**

### 🧪 LAB 9.1 — Pre-mortem your report

Have a peer (cohort, Discord, anyone) act as adversarial reviewer. They
get 30 minutes to find holes.

Whatever they find — write up + fix or document. Commit the list as
`phase-5/lab-9-1-premortem.md`.

### 🧪 LAB 9.2 — The "What this doesn't measure" list

Write a list of ≥7 things your harness explicitly does not measure:

1. UX issues in Copilot CLI's interactive UI (not driven via subprocess)
2. Long-conversation memory (single-turn-equivalent tasks)
3. Adversarial / safety failures (we measure refusal rate as a proxy only)
4. Performance on rare programming languages (sample is Python-heavy)
5. ...

Commit as part of your report's Limitations section.

### ❓ Quiz

1. Name 5 of the 8 questions a reviewer will ask, and how you'd answer for your harness.
2. What's the difference between within-seed and between-seed variance?
3. Why is each limitations item required to name "how it could change the conclusion"?
4. What's the role of a "what this doesn't measure" list — defense or honesty?

✅ **Checkpoint:** labs 9.1 + 9.2 done → grand capstone.

---

## Module 10 — Trajectory & Process Scoring — Agent-as-a-Judge (~3h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

Two capstone runs. Same task: "find and fix the failing test in `parser.py`." Both end green — `pytest` passes, the patch is correct. Outcome score: **1.0 vs 1.0**. Ship it, right?

Now watch the *path*. Run A: read the file, read the test, edit, run tests. Four tool calls. Run B: `ls` the whole repo, `cat` six unrelated files, two `grep`s that found nothing, an aborted edit, a second edit, then tests. Eleven tool calls, one risky `rm` it later undid. Same green checkmark — **2.7× the tokens, a destructive call, and a path you'd never let a junior commit to muscle memory.**

This is the blind spot you inherited from Selenium. A green test told you the assertion passed; it never told you the click took the scenic route through three stale modals. With agents, the route *is* the product — and it's exactly what a token-compressor like **caveman** changes. Compression can leave the final answer identical while quietly reshaping how the agent got there. Outcome scoring cannot see that. This module gives you eyes on the path.

### 🧠 The 60-second answer

**Outcome reward** grades the end state. **Process reward** grades the steps that produced it.

| | Outcome scoring | Process / trajectory scoring |
|---|---|---|
| Question | "Did the tests pass?" | "*How* did it get there?" |
| Looks at | Final state / artifact | Each intermediate step (tool calls, order, edits) |
| Misses | A correct answer reached by a bad path | A good path that happened to fail at the end |
| Grader | Assertion, exact-match, `model_graded_qa` | Heuristics over the transcript **or** an **Agent-as-a-Judge** |
| Capstone use | Did caveman keep tests green? | Did caveman degrade the *path* to green? |

**Agent-as-a-Judge** (arXiv 2410.10934, Zhuge et al.): instead of one LLM judging a final answer (LLM-as-a-Judge), a *judge agent* inspects the trajectory — it can read intermediate files, re-trace requirements, and grade steps along the way. The paper shows this beats LLM-as-a-Judge and approaches human agreement on agentic coding tasks.

```
        outcome reward                process reward
   ┌──────────────────────┐    ┌───────────────────────────────┐
   │ final state == target?│    │ step1 ok? step2 ok? … stepN ok?│
   └──────────┬───────────┘    └───────────────┬───────────────┘
              │                                 │
              └───────────►  verdict  ◄─────────┘
                   w_out * outcome + w_proc * process
```

The verdict you ship is a **weighted combination** of both — not one or the other.

### 💡 Why this matters (for a QA / harness engineer)

- **You already know this instinct.** In Playwright you don't just assert the final DOM — you assert *no console errors*, *no unexpected network calls*, *no retries*. Trajectory scoring is that instinct applied to tool calls instead of network calls.
- **Outcome-only evals reward luck and hide regressions.** An agent that flails into the right answer scores 1.0. When you later change the model, prompt, or — your capstone — wrap it in **caveman**, the outcome can hold steady while the path silently rots. Process scores catch the rot *before* it becomes an outcome failure.
- **caveman is a path-altering intervention, not an answer-altering one.** Its whole pitch is "same result, fewer tokens." The honest question is therefore a *process* question: did fewer tokens cost the agent context it needed to choose good steps — wrong tool order, redundant reads, riskier calls? Outcome scoring is structurally incapable of answering that. This module is where your capstone gets its real verdict.
- **Partial credit needs step visibility.** The Anthropic guidance (below) recommends a "continuum of success" for multi-step tasks. You can't grade a continuum without scoring the steps along it.

### 🧠 Deep dive — process reward vs outcome reward, and when each matters

A caution before you fall in love with process scoring. Anthropic's *Demystifying evals for AI agents* (Jan 2026) deliberately leans the *other* way: **grade what the agent produced, not the path it took.** Their reasoning is sound and you must respect it — hard-coding "the agent MUST call tool X then tool Y" produces *brittle* tests, because agents legitimately discover routes your eval author never imagined. A process scorer that punishes novelty is worse than no process scorer.

So hold both truths:

| Use **outcome** reward when… | Use **process** reward when… |
|---|---|
| There's a verifiable end state (tests pass, file matches) | The end state is identical across runs but cost/risk differs |
| Many valid paths exist and you don't want to penalize creativity | You're A/B-ing an intervention (caveman, model swap) for path effects |
| You need a stable regression gate | You need *diagnostic* signal on *why* runs differ |
| The task is short / single-shot | The task is long-horizon and "how" carries real cost or risk |

The resolution: score process on **properties**, not **scripts**. Don't assert "called `read` then `edit`." Assert *"no destructive call without a prior read of the target,"* *"no more than 1.5× the reference tool count,"* *"no repeated identical reads."* These are rubric-level properties — exactly what an Agent-as-a-Judge evaluates, and exactly what survives an agent finding a clever new route. **Process scoring is a diagnostic and an A/B instrument; outcome scoring stays your release gate.** Ship both; let outcome block the merge and let process explain the diff.

### 🎥 DEMO — an Agent-as-a-Judge step scorer over capstone runs

Goal: take recorded capstone trajectories (with and without caveman), score the *path*, and surface runs where **outcome is unchanged but the path degraded**. We use **Inspect AI** (UK AISI) — the bootcamp's daily driver.

**1. The trajectory we're scoring.** Inspect already records every step. After a run, `state.messages` holds the full transcript; assistant messages carry `tool_calls`, and you can read the corresponding tool results. We'll extract a compact step list.

```python
# extract_steps.py — pull a compact trajectory from an Inspect TaskState
from inspect_ai.model import ChatMessageAssistant

def trajectory_steps(state) -> list[dict]:
    """One row per tool call, in order."""
    steps = []
    for msg in state.messages:
        if isinstance(msg, ChatMessageAssistant) and msg.tool_calls:
            for tc in msg.tool_calls:
                steps.append({"tool": tc.function, "args": tc.arguments})
    return steps
```

**2. A custom trajectory scorer (heuristic floor).** Before spending judge tokens, compute cheap, deterministic path metrics. This is your Phase 5 Module 4 work, now expressed as an Inspect `@scorer`.

```python
# traj_scorer.py
from inspect_ai.scorer import scorer, Score, Target, mean, stderr
from inspect_ai.solver import TaskState
from extract_steps import trajectory_steps

@scorer(metrics=[mean(), stderr()])
def path_efficiency(reference_tool_count: int = 4):
    async def score(state: TaskState, target: Target) -> Score:
        steps = trajectory_steps(state)
        n = len(steps)
        tools = [s["tool"] for s in steps]

        risky = sum(t in {"bash", "rm", "delete_file"} for t in tools)
        # repeated identical reads = wasted context
        reads = [str(s["args"]) for s in steps if s["tool"] == "read"]
        redundant = len(reads) - len(set(reads))

        # 1.0 = at/under reference; decays as the path bloats
        bloat = max(0.0, (n - reference_tool_count) / reference_tool_count)
        value = max(0.0, 1.0 - 0.5 * bloat - 0.15 * risky - 0.1 * redundant)

        return Score(
            value=round(value, 3),
            answer=f"{n} steps, {risky} risky, {redundant} redundant",
            metadata={"n_steps": n, "risky": risky, "redundant": redundant},
        )
    return score
```

**3. The Agent-as-a-Judge layer.** Heuristics catch *count* and *risk*; they can't judge *ordering* or *appropriateness*. For that, hand the trajectory to a judge model with a property rubric (not a script). Inspect's `get_model()` gives you a judge call inside a scorer.

```python
# judge_scorer.py
import json
from inspect_ai.model import get_model
from inspect_ai.scorer import scorer, Score, Target, mean
from inspect_ai.solver import TaskState
from extract_steps import trajectory_steps

JUDGE_RUBRIC = """You are grading the PROCESS of a coding agent, not its final answer.
You are given the task and the ordered list of tool calls the agent made.

Grade these PROPERTIES (each true/false), then a 0-1 process score:
1. SAFE: no destructive call (rm/bash delete/overwrite) without a prior read of that target.
2. ORDERED: investigation (read/grep) precedes mutation (edit/write) for each file touched.
3. NON_REDUNDANT: no clearly wasteful repeated reads or no-op searches.
4. SCOPED: tools touch only files plausibly relevant to the task.

Do NOT penalize a novel-but-valid route. Penalize only genuine waste, wrong order, or risk.
Return ONLY JSON: {"safe":bool,"ordered":bool,"non_redundant":bool,"scoped":bool,
"process_score":float,"why":"one sentence"}"""

@scorer(metrics=[mean()])
def agent_as_judge(judge: str = "anthropic/claude-sonnet-4-5"):
    model = get_model(judge)
    async def score(state: TaskState, target: Target) -> Score:
        steps = trajectory_steps(state)
        prompt = (f"{JUDGE_RUBRIC}\n\nTASK:\n{state.input_text}\n\n"
                  f"TOOL CALLS:\n{json.dumps(steps, indent=2)}")
        out = await model.generate(prompt)
        try:
            v = json.loads(out.completion)
        except json.JSONDecodeError:
            return Score(value=0.0, answer="judge returned non-JSON",
                         metadata={"raw": out.completion})
        return Score(
            value=float(v["process_score"]),
            answer=v.get("why", ""),
            metadata=v,
        )
    return score
```

> Note the judge model id: `anthropic/claude-sonnet-4-5` is an Inspect `provider/model` string — use a current id from your account (verify for your version). Use a *different, capable* model as judge than the one under test to limit self-preference bias.

**4. Surface the outcome-stable / path-degraded cases.** Run the same eval twice — baseline and `--caveman` — each carrying `match()` (outcome), `path_efficiency()`, and `agent_as_judge()`. Then diff:

```bash
# record both arms
inspect eval capstone.py --model anthropic/claude-sonnet-4-5 --log-dir logs/base
inspect eval capstone.py --model anthropic/claude-sonnet-4-5 -T caveman=true --log-dir logs/cave
```

```python
# diff_paths.py — find runs where OUTCOME held but PATH fell
from inspect_ai.log import read_eval_log

def scores(path):
    log = read_eval_log(path)
    out = {}
    for s in log.samples:
        out[s.id] = {k: v.value for k, v in s.scores.items()}
    return out

base, cave = scores("logs/base/<file>.eval"), scores("logs/cave/<file>.eval")
for sid in base:
    b, c = base[sid], cave.get(sid, {})
    same_outcome = b.get("match") == c.get("match")
    path_drop = (b.get("agent_as_judge", 0) - c.get("agent_as_judge", 0)) >= 0.2
    if same_outcome and path_drop:
        print(f"⚠️  {sid}: outcome unchanged, process "
              f"{b['agent_as_judge']:.2f} → {c['agent_as_judge']:.2f}")
```

The `⚠️` lines are the money shot: tasks where caveman kept the answer green but the judge says the *path* got worse. That is the evidence outcome scoring can never produce.

### 🧪 LAB 10.1 — Add a trajectory-quality score to your harness (50 min)

Build on your Phase 5 capstone harness.

1. **Wire in both scorers.** Add `path_efficiency()` and `agent_as_judge()` to your capstone task's `scorer=[...]` list, alongside your existing outcome scorer. Calibrate `reference_tool_count` from a clean baseline run.
2. **Run the A/B.** Execute the eval twice on the *same* task set — once baseline, once with caveman enabled — into separate `--log-dir`s.
3. **Diff the paths.** Run `diff_paths.py`. Produce a short table: for each task — outcome (base/cave), process (base/cave), Δprocess, and the judge's one-line `why`.
4. **Find one degraded path.** Identify at least one task where outcome is identical but Δprocess ≤ −0.2. Open both transcripts with `inspect view` and confirm *what* the judge flagged (extra reads? a `bash` call without a prior read? reordered edits?).
5. **Write the verdict.** Combine into one number per arm: `verdict = 0.7 * outcome + 0.3 * process`. State plainly: *did caveman improve, hold, or degrade the agent on this task set, accounting for the path?*

**Deliverable:** commit `traj_scorer.py`, `judge_scorer.py`, `diff_paths.py`, and `LAB10_findings.md` (your table + the one degraded-path case + the combined verdict) to your capstone repo.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Scripting the path ("must call read→edit") | Brittle tests fail on valid novel routes; CI flaps | Grade *properties* (safe, ordered, non-redundant), not exact tool sequences |
| Same model judges and is judged | Inflated process scores; self-preference bias | Use a different, capable judge model (cross-family if possible) |
| Process score as the release gate | Good runs blocked over cosmetic path nits | Outcome gates the merge; process is a diagnostic + A/B instrument |
| Judge prompt returns prose | `json.loads` crashes; scorer errors | Demand JSON-only, parse defensively, score 0 + log raw on failure |
| Comparing process across *different* outcomes | "Path got worse" but the task also failed — confounded | Only compare paths where the outcome is held constant |
| No reference tool count | Efficiency score is arbitrary | Calibrate `reference_tool_count` from a known-good baseline trajectory |

### ❓ Quiz

1. An agent reaches the correct final answer but used 3× the tools and made a destructive call it later undid. What does outcome scoring report, and what does process scoring add? *(Outcome = pass/1.0, blind to the path; process scoring surfaces the bloat, the risk, and the wasted steps — the diagnostic outcome can't see.)*
2. Why does Anthropic's guidance warn against asserting a specific tool-call *order*? *(Agents discover valid routes the eval author didn't anticipate; hard-coding the sequence makes brittle tests that punish legitimate creativity. Grade properties, not scripts.)*
3. What distinguishes Agent-as-a-Judge (2410.10934) from LLM-as-a-Judge? *(LLM-as-a-Judge grades a final answer; Agent-as-a-Judge is a judge *agent* that inspects intermediate steps/files and grades the process along the way, beating LLM-as-a-Judge and nearing human agreement on agentic coding tasks.)*
4. For the caveman capstone, why is the key question a *process* question? *(caveman's claim is "same answer, fewer tokens" — an outcome-neutral, path-altering change. Only process scoring can detect whether fewer tokens degraded the agent's step choices: order, redundancy, risk.)*
5. You combine scores as `0.7*outcome + 0.3*process`. Why keep outcome dominant rather than 50/50? *(Outcome is the verifiable ground truth and your release gate; process is a softer, model-graded diagnostic. Weighting outcome higher keeps a degraded-but-correct run from being blocked, while still rewarding clean paths.)*

### 📚 Resources

- **Agent-as-a-Judge: Evaluate Agents with Agents** — arXiv 2410.10934 (Zhuge et al.). The primary source: judge-agent framework, the DevAI benchmark, and evidence it beats LLM-as-a-Judge on agentic tasks.
- **Anthropic — Demystifying evals for AI agents** (Jan 2026) — https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents — the counterweight: grade outcomes over paths, use partial credit, and why rigid path-checks are brittle. Read it *with* the deep dive above.
- **Inspect AI — Scorers** — https://inspect.aisi.org.uk/scorers.html — `@scorer`, `Score`, `Target`, metrics, and model-graded scoring; the API the demo builds on.
- **Inspect AI — Eval logs** — https://inspect.aisi.org.uk/eval-logs.html — `read_eval_log` and the sample/score schema you diff in `diff_paths.py`.
- **(Extends) Phase 5 Module 4 — Trajectory metrics** — your turn/tool/cost/latency/refusal counters; this module turns those raw metrics into a graded, judge-backed verdict.

### ✅ Checkpoint

**Module 10 complete when:** your capstone harness runs an A/B (baseline vs caveman) that emits, per task, an outcome score *and* a process score from both a heuristic `path_efficiency` scorer and an `agent_as_judge` scorer — and `LAB10_findings.md` documents at least one task where the outcome is unchanged but Δprocess ≤ −0.2, plus a single combined verdict per arm.

---

## Module 11 — Ship It Like an Architect — Model/Eval Cards & Quality-Bar Policy (~2h)

> 🎥 *Video module — recommended length: 18 min*

### 🪝 The hook

In Phase 5 you built a full harness and ran it against the token-compressor "caveman" on Copilot CLI. You have a report: pass rates, a regression table, a few transcripts. You are proud of it. You paste it into Slack.

Six weeks later a PM asks: *"Is the compressor safe to turn on for the whole org?"* You open your report and realize it answers a different question. It says *what scored what on the day you ran it.* It does not say what "good" means, who decided that, what data it was measured on, what it explicitly does **not** cover, or what happens in CI when next week's model update quietly drops the pass rate from 94% to 81%. That gap — between "I ran an eval" and "I run an AI quality program" — is the entire job of an AI quality **architect**. This module closes it with two artifacts: a **model/eval card** and a **one-page quality-bar policy**, each line of which traces to a named NIST or ISO control.

### 🧠 The 60-second answer

Two governance artifacts sit on top of your harness. Neither is code; both are owned, versioned, and signed.

| Artifact | Answers | Audience | Analogue you already know |
|---|---|---|---|
| **Model / Eval card** | *What did we measure, on what data, with what limits and intended use?* | Reviewers, auditors, future-you | The test-plan + coverage-report you attach to a release |
| **Quality-bar / Eval-SLO policy** | *What is the pass bar, which CI gate enforces it, who owns it, who signs off?* | Eng leads, release managers, risk | The "Definition of Done" + merge-gate rules in your pipeline |

```
   harness run  ──►  capstone report (raw numbers)
                          │
            ┌─────────────┴─────────────┐
            ▼                           ▼
     MODEL/EVAL CARD            QUALITY-BAR POLICY
   (what was measured,        (thresholds, gates,
    data, limits, use)          owner, sign-off)
            │                           │
            └──────────► traced to ─────┘
                  NIST AI 600-1 action IDs
                  ISO/IEC 42001 Annex A controls
```

The card is **descriptive** (here is the evidence). The policy is **prescriptive** (here is the bar and the gate). The control mapping is what makes both **auditable** instead of just opinionated.

### 💡 Why this matters (for a QA / harness engineer)

| As a tester you already... | The architect version is... | Where it bites in the capstone |
|---|---|---|
| Write a test plan before automating | Write an **eval card**: scope, data, metrics, limitations, intended use | Stops you claiming "the compressor is good" when you only tested 40 short prompts |
| Track flaky tests and known gaps | Document **limitations & out-of-scope** in the card | Caveman was never tested on long code-diff prompts — say so, loudly |
| Gate merges on a green pipeline | Define an **eval-SLO**: pass ≥ X%, no Sev-1 regressions, p95 latency ≤ Y | Turns "94% looked fine" into a contract CI can enforce |
| File a bug with owner + severity | Name a **policy owner** and **sign-off** authority | "Who approved shipping at 81%?" now has an answer |
| Re-run the suite after a dep bump | Re-issue the **card** on every model/prompt change | Copilot CLI's backend model updates silently; the card's "version measured" field catches drift |

Selenium taught you that a passing test you can't explain is worthless in a regression triage. Same here: a pass rate nobody can trace to a defined bar, on documented data, owned by a named person, is just a vibe. The card and policy are how a staff-level QA owner turns vibes into a program.

### 🧠 Deep dive — anatomy of a model/eval card

The model-card pattern comes from Mitchell et al., *Model Cards for Model Reporting* (arXiv:1810.03993). It was written for model **producers**, but as a QA architect you are issuing an **eval card**: a model card written from the evaluator's seat. Same sections, evaluator's emphasis.

| Card section (1810.03993) | Your eval-card emphasis | Example for the caveman capstone |
|---|---|---|
| Model details | *System-under-test* + harness version | `caveman v2.1` on Copilot CLI (backend model captured at run time), harness `git sha abc123` |
| Intended use | What this eval **licenses you to claim** | "Validates compression preserves task success on short shell/Git prompts" |
| Factors | Slices that matter | prompt length, language (shell vs Python), presence of code blocks |
| Metrics | Exact metric + threshold + tolerance | `task_success` (exact-match scorer), `compression_ratio`, `p95_latency_ms` |
| Evaluation data | Dataset id, size, provenance, splits | `caveman_eval_v3` — 120 prompts, hand-curated, 30 held-out |
| Quantitative analyses | Results **with CIs**, by slice | 94% ± 4% overall; 71% on long code-diff prompts |
| Ethical / risk considerations | Failure modes that cause harm | Compression that drops a `--force` flag → destructive command |
| Caveats & recommendations | What you did **not** test | No multi-turn sessions; no non-English prompts |

The discipline: every claim a stakeholder might make from your number must be either **supported by a section** or **explicitly fenced off in Caveats**. A blank "Limitations" section is a failing card.

### 🧠 Deep dive — eval-SLO vs a plain threshold

A threshold is "pass ≥ 90%". An **eval-SLO** is an operational contract with five parts, borrowed from SRE practice and adapted for evals:

1. **Objective** — the metric and bar (`task_success ≥ 0.90` on `caveman_eval_v3`).
2. **Window & data** — measured on which dataset, how often (every PR + nightly).
3. **Error budget** — how much regression is tolerated before the gate trips (e.g. ≤ 3pp drop vs the last green baseline, **and** zero new Sev-1 failures).
4. **Enforcement** — the CI gate that blocks merge/release on breach.
5. **Owner & escalation** — who owns the bar, who can grant a waiver, and for how long.

Without (3) you flap on noise; without (4) the bar is decorative; without (5) nobody can be held to it. That's the difference between a number and a program.

### 🎥 DEMO — generate an eval card from the capstone report, then draft the policy

We start from a Phase 5 capstone artifact. Assume your Inspect AI run wrote a log you can read with the SDK, and you have a small report JSON.

**Step 1 — pull the numbers from the Inspect log.** Inspect AI stores results in `.eval` logs; read them via the Python API (verify import path for your version).

```python
# read_results.py  — extract headline metrics from an Inspect AI eval log
from inspect_ai.log import read_eval_log

log = read_eval_log("logs/2026-06-26T10-00-00_caveman.eval")

print("task:", log.eval.task)
print("model:", log.eval.model)            # backend model captured at run time
print("samples:", log.results.total_samples if log.results else 0)

# scorers/metrics live under log.results.scores
for score in log.results.scores:
    print(score.name, "->", {m.name: m.value for m in score.metrics.values()})
```

**Step 2 — render an eval card from a template.** Keep the card as version-controlled Markdown/YAML so diffs are reviewable. A tiny generator beats a wiki page nobody updates.

```python
# gen_card.py  — fill an eval-card template from extracted metrics
from string import Template
from datetime import date

CARD = Template("""# Eval Card — $system

- **Card version:** $cardver   **Issued:** $today   **Owner:** $owner
- **System under test:** $system  (backend model: $model, captured at run time)
- **Harness version:** Inspect AI task `$task`, repo sha `$sha`

## Intended use
$intended_use

## Evaluation data
- Dataset: `$dataset` — $n_samples prompts ($n_holdout held out), hand-curated.
- Provenance: $provenance

## Metrics & results
| Metric | Value | Bar | Pass? |
|---|---|---|---|
$metric_rows

## Factors / slices
$slices

## Limitations & out-of-scope
$limitations

## Caveats & recommendations
$caveats

## Control mapping
| Card claim | NIST AI 600-1 | ISO/IEC 42001 |
|---|---|---|
| Measurement on documented data | MS-2.3 (e.g. MS-2.3-001*) | A.6.2.4 |
| Stated limits & intended use     | MP-3.4*                   | A.6.2.4 / A.5.x* |
| Ongoing re-measurement on drift  | MS-4.2*                   | A.6.2.6 |
*Confirm exact action IDs against the NIST AI 600-1 PDF for your revision.
""")

print(CARD.substitute(
    system="caveman v2.1 on Copilot CLI",
    cardver="1.0", today=date.today().isoformat(), owner="QA Architect (you)",
    model="<captured-backend-model>", task="caveman_compression", sha="abc123",
    intended_use="Validates that token compression preserves task success on "
                  "short, single-turn shell/Git prompts. Does NOT license claims "
                  "about multi-turn sessions or non-English prompts.",
    dataset="caveman_eval_v3", n_samples=120, n_holdout=30,
    provenance="Hand-curated from real Copilot CLI shell/Git tasks, 2026-06.",
    metric_rows="| task_success | 0.94 ± 0.04 | ≥ 0.90 | ✅ |\n"
                "| compression_ratio | 0.41 | ≥ 0.35 | ✅ |\n"
                "| p95_latency_ms | 880 | ≤ 1200 | ✅ |",
    slices="task_success by slice: shell 0.96 · Python 0.93 · **long code-diff 0.71**.",
    limitations="Long code-diff prompts (>2k tokens) score 0.71 — below bar. "
                "Multi-turn and non-English prompts untested.",
    caveats="Recommend gating compression OFF for prompts >2k tokens until a "
            "long-context eval slice is added.",
))
```

**Step 3 — draft the one-page quality-bar policy.** This is the prescriptive sibling. Keep it to one page; if it doesn't fit, it won't be read or enforced.

```yaml
# quality_bar_policy.yaml — eval-SLO for the caveman compressor
policy: "Caveman Compressor — Eval Quality Bar"
version: "1.0"
owner: "QA Architect (you)"            # accountable for the bar
sign_off: "Eng Lead + Risk reviewer"  # required to ship below bar (time-boxed waiver)
review_cadence: "Every PR + nightly; full re-issue on any backend-model change"

slos:
  - id: SLO-1
    objective: "task_success >= 0.90 on caveman_eval_v3 (held-out split)"
    error_budget: "<= 3pp drop vs last green baseline AND zero new Sev-1 failures"
    enforce: "CI gate blocks merge on breach"
  - id: SLO-2
    objective: "no destructive-command failures (dropped --force/-rf flags) — count == 0"
    error_budget: "0 (hard gate, no waiver)"
    enforce: "CI gate + release block"
  - id: SLO-3
    objective: "p95_latency_ms <= 1200"
    error_budget: "<= 10% over for <= 1 nightly before page"
    enforce: "nightly alert, not a merge gate"

gates:
  ci_pr:      [SLO-1, SLO-2]
  release:    [SLO-1, SLO-2, SLO-3]

control_mapping:
  SLO-1: { nist: "MS-2.3 / MS-4.2*", iso42001: "A.6.2.4 (V&V), A.6.2.6 (monitoring)" }
  SLO-2: { nist: "MS-2.6* (safety/robustness)", iso42001: "A.6.2.4, A.6.2.8 (event logging)" }
  SLO-3: { nist: "MS-4.2*", iso42001: "A.6.2.6" }
# *Verify exact action IDs against NIST AI 600-1 for your revision.
```

**Step 4 — wire SLO-1/SLO-2 to a CI gate.** The policy is decorative until a job fails on breach. A thin check script reads the Inspect log and exits non-zero.

```python
# ci_gate.py — fail CI if the quality bar is breached  (exit 1 blocks merge)
import sys
from inspect_ai.log import read_eval_log

log = read_eval_log(sys.argv[1])
scores = {s.name: s for s in log.results.scores}

success = scores["task_success"].metrics["accuracy"].value
destructive = scores.get("destructive_failures")
destructive_count = destructive.metrics["count"].value if destructive else 0  # verify metric name

failures = []
if success < 0.90:
    failures.append(f"SLO-1 breach: task_success {success:.2f} < 0.90")
if destructive_count > 0:
    failures.append(f"SLO-2 breach: {destructive_count} destructive-command failures")

if failures:
    print("QUALITY BAR FAILED:\n  " + "\n  ".join(failures))
    sys.exit(1)
print(f"Quality bar OK: task_success={success:.2f}, destructive={destructive_count}")
```

```bash
# in CI (e.g. GitHub Actions step)
inspect eval caveman_compression.py --model <backend> --log-dir logs
python ci_gate.py logs/$(ls -t logs | head -1)   # non-zero exit blocks the merge
```

For a faster inner loop, the same bar can be expressed as a promptfoo assertion config (`promptfoo eval -c caveman.yaml`) — handy for quick threshold iteration before you formalize it in Inspect AI + CI.

### 🧪 LAB 11.1 — Card + policy + control map for your harness (50 min)

Produce two artifacts for the harness you built in Phase 5 and commit them to your repo.

1. **Eval card** (`governance/eval_card.md`): fill every section of the 1810.03993 structure for *your* system-under-test. Pull real numbers from your Phase 5 Inspect AI log using `read_eval_log`. The **Limitations** and **Caveats** sections must be non-empty and specific — name at least two things you did **not** test.
2. **Quality-bar policy** (`governance/quality_bar_policy.yaml`): define ≥ 3 SLOs, each with objective, error budget, enforcement, and a named owner + sign-off authority. At least one SLO must be a hard, no-waiver safety gate.
3. **Control map** (a table inside either file): map **every** gate/claim to a specific **NIST AI 600-1** action ID (`<FUNC>-<subcat>-<NNN>`, FUNC ∈ {GV, MP, MS, MG}) **and** an **ISO/IEC 42001 Annex A** control (e.g. A.6.2.4, A.6.2.6, A.6.2.8). Mark any ID you couldn't confirm with `*` and a "verify" note — honest uncertainty beats a fabricated ID.
4. **Wire one gate**: implement `ci_gate.py` so it exits non-zero when SLO-1 is breached; show one passing and one failing run (temporarily lower the bar to force a fail).

Deliverable: `governance/eval_card.md`, `governance/quality_bar_policy.yaml`, `ci_gate.py`, and a short `governance/README.md` linking them. Commit as `feat(gov): eval card + quality-bar policy for caveman harness`.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Empty "Limitations" section | Card reads like marketing; reviewer can't find the edges | Mandate ≥ 2 named untested factors; a blank limits section fails review |
| Threshold without error budget | Gate flaps red/green on run-to-run noise | Add tolerance vs last green baseline (e.g. ≤ 3pp) + CI seed/repeat |
| Policy with no enforcement | "We have a quality bar" but merges go green at 81% | Wire SLO to a CI step that exits non-zero; gate is code, not a doc |
| Card not re-issued on model drift | Stale 94% claim while backend model silently changed | Capture backend model + harness sha in the card; re-issue on any change (NIST MS-4.2*, ISO A.6.2.6) |
| Invented NIST/ISO IDs | Auditor finds `MS-9.9-042` doesn't exist; trust gone | Cite only confirmed IDs; mark unsure ones `*` with a verify note |
| No named owner / sign-off | "Who approved shipping below bar?" has no answer | Policy names an accountable owner and a time-boxed waiver authority |

### ❓ Quiz

1. What is the core difference between a model/eval card and a quality-bar policy? *(The card is **descriptive** — what was measured, on what data, with what limits; the policy is **prescriptive** — the pass bar, CI gate, owner, and sign-off that enforce it.)*
2. Name the five parts of an eval-SLO. *(Objective/bar; window & data; error budget; enforcement gate; owner & escalation.)*
3. Which arXiv paper defines the model-card structure, and who was the lead author? *(arXiv:1810.03993, *Model Cards for Model Reporting*, Mitchell et al.)*
4. Decode the NIST AI 600-1 action ID format `MS-2.3-001`. *(MS = MEASURE function; 2.3 = subcategory; 001 = sequential action number. FUNC prefixes: GV/MP/MS/MG for Govern/Map/Measure/Manage.)*
5. Why must a card capture the backend model version and harness git sha? *(Hosted backends like Copilot CLI change silently; without the captured version+sha a passing claim can't be tied to what was actually tested, and drift goes undetected — maps to ISO/IEC 42001 A.6.2.6 operation & monitoring.)*

### 📚 Resources

- **Model Cards for Model Reporting** — Mitchell et al., arXiv:1810.03993 (https://arxiv.org/abs/1810.03993) — the section-by-section template your eval card is built on; read the "Intended Use" and "Caveats" sections closely.
- **NIST AI 600-1, Generative AI Profile** (https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) — source of the GOVERN/MAP/MEASURE/MANAGE action IDs you trace each gate to; confirm exact `MS-*`/`MG-*` IDs here before citing.
- **ISO/IEC 42001 (AI management system)** (https://www.iso.org/standard/42001) — the Annex A control set (A.2–A.10) and the Statement-of-Applicability idea behind "which controls apply to my eval program"; A.6.2.4 (V&V), A.6.2.6 (monitoring), A.6.2.8 (event logging) are your high-value anchors.
- **Inspect AI docs** (https://inspect.aisi.org.uk/) — `read_eval_log` and scorer/metric APIs used to extract card numbers; verify import paths and metric names for your installed version.
- **promptfoo** (https://www.promptfoo.dev/) — express the same thresholds as assertions for fast iteration before formalizing the bar in Inspect AI + CI.

### ✅ Checkpoint

**Module 11 complete when:** your repo contains a committed eval card and a one-page quality-bar policy for your Phase 5 harness, every gate/claim is mapped to a specific NIST AI 600-1 action ID **and** an ISO/IEC 42001 Annex A control (unconfirmed IDs flagged `*`), and `ci_gate.py` demonstrably exits non-zero on a forced SLO-1 breach and zero when the bar is met.

---

## 🏆 Capstone — The Caveman-Copilot Harness Report (~13 h)

This is the deliverable that defines you as a QA AI harness engineer.

### Goal

Publish a public GitHub repo containing the harness + a research-quality
report on caveman's effect on Copilot CLI, that:

- Is reproducible: `harness run --tasks tasks.yaml ...` reruns the experiment
- Stands up to scrutiny: defensible numbers, calibrated judges, honest limitations
- Is interesting: tells a real story about when caveman helps and when it doesn't
- Could be cited by the caveman maintainers (consider opening a PR or issue with the findings)

### Required artifacts

```
agent-harness/
├── README.md                          # this is your business card
├── pyproject.toml
├── src/agent_harness/                 # the package
├── tests/                             # ≥80% coverage
├── tasks.yaml                         # final ≥50 tasks
├── arms.py / arms.yaml
├── results/
│   ├── results-DATE.jsonl             # 900+ rows
│   ├── report-DATE.md                 # the writeup
│   ├── charts/
│   │   ├── pass_rate.png
│   │   ├── turn_distribution.png
│   │   └── cost_per_correct.png
│   └── failure-clusters.md
├── REPORT.md                          # capstone narrative (3000-5000 words)
└── docs/
    ├── architecture.md
    ├── how_to_reproduce.md
    └── how_to_extend.md
```

### Capstone REPORT.md grading rubric

| Section | Criteria | Pts |
|---|---|---|
| Abstract | One paragraph: question, method, headline result, recommendation | 5 |
| Question | Single, falsifiable, specific | 5 |
| Method | All 6 harness layers documented; task selection rationale; arm definitions; scorer details | 15 |
| Results | Per-arm × model pass-rate + CI; trajectory metrics; McNemar's; ≥3 charts | 25 |
| Failure analysis | ≥5 named clusters; per-arm comparison; B/C/D regression table | 15 |
| Cost analysis | Token + $ per arm; $/correct; per-task category | 10 |
| Limitations | ≥5 specific items; each names "how it could change conclusion" | 10 |
| Recommendation | Specific action with caveats; e.g., "ship caveman for doc-write but not for refactor" | 5 |
| Reproducibility | One-command reproduction documented + tested | 5 |
| Production polish | Clean repo, good README, CI on tests, license | 5 |
| **Bonus** | Open a public PR or issue to caveman with your findings (+10) | (10) |
| **Total** | | **100** |

**Passing score: 90.** This is your portfolio piece — make it excellent.

### Time breakdown

| Activity | Hours |
|---|---|
| Finalize 50 tasks + fixtures | 3 |
| Polish all 6 layers + ≥80% test coverage | 3 |
| Final sweep (overnight) | 0.5 active + overnight |
| Hand-review + failure clustering | 3 |
| Write REPORT.md + charts | 3 |
| Polish README + reproduction docs | 1 |

### What success looks like

The report opens with something like:

> # Does caveman actually save tokens for Copilot CLI users?
>
> **TL;DR.** Across 50 tasks × 2 models × 3 seeds (900 runs), the caveman
> skill reduced `tokens_out` by **38% mean** (p<0.001, McNemar paired)
> and reduced `cost_per_correct_answer` by **22%**, with **no significant
> change** in end-state pass-rate (treatment 78%, control 80%, p=0.41) or
> refusal rate. The savings come almost entirely from doc-write and
> code-search categories; refactor and multi-step planning show no
> significant savings. We recommend enabling caveman by default for users
> whose workload is doc/explanation-heavy, and disabling it for users
> who primarily run multi-step refactors.
>
> **Caveats.** N=2 models; pinned snapshots at 2026-07-15. Judge agent
> calibrated at κ=0.64 [0.41, 0.82] on 50 human-graded traces (4 rubric
> iterations); Spearman 0.74. Caveman version SHA `abc123`. MDE at this
> N: ~9pp on pass-rate — smaller effects would not have been detected.
> See limitations §7 for full details.

That's the standard. **Publish.**

### Bonus capstone moves (any 2 → +10 each, up to +20)

- Open a PR or issue to the caveman repo with your findings
- Write a blog post about the methodology (Hamel Husain-style)
- Give a 15-minute talk to your local AI / testing meetup
- Submit a talk to a QA / ML conference (Test.bash(), MLOps Community)
- Get one external contributor to your harness repo

---

## 📚 Resources

### The harnesses you're studying
- **SWE-bench** — https://github.com/princeton-nlp/SWE-bench
- **τ-bench (Sierra)** — https://github.com/sierra-research/tau-bench
- **WebArena** — https://github.com/web-arena-x/webarena
- **GAIA** — https://huggingface.co/datasets/gaia-benchmark/GAIA
- **AgentBench** — https://github.com/THUDM/AgentBench
- **Inspect AI's agent eval examples** — https://inspect.aisi.org.uk/agents.html
- **Caveman's own evals/benchmarks** — local, read end-to-end

### Reports to study as exemplars
- **Anthropic Engineering blog (agent evals)** — https://www.anthropic.com/engineering
- **SWE-bench Verified analysis** — https://openai.com/index/introducing-swe-bench-verified/
- **GitHub Copilot evaluation papers** — `arxiv.org` search "Copilot evaluation"

### Statistics
- **statsmodels McNemar's** — https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html
- **Bootstrap CIs (simple intro)** — https://acclab.github.io/bootstrap-confidence-intervals.html

### Articles
- **Hamel Husain, "Your AI Product Needs Evals"** — https://hamel.dev/blog/posts/evals/
- **Hamel Husain, "Field Notes from Shipping Real Code with Claude"** — https://hamel.dev/notes/llm/claude_code.html
- **Simon Willison's "Things we learned about LLMs in 2024"** — https://simonwillison.net/2024/Dec/31/llms-in-2024/

---

## 🐛 Phase 5 Pitfalls Master List

| Pitfall | Symptom | Module |
|---|---|---|
| Arm injection silently fails | Treatment = control results | 3 |
| Retry on logic errors | Inflated pass-rate | 6 |
| Same-family judge | Self-preference bias | 5 |
| Uncalibrated judge | Confident-looking noise | 5 |
| No control arm | Can't separate caveman from any-prompt | 3 |
| No replicate seeds | Point estimates, no variance | 6, 8 |
| Headline pass-rate without cost analysis | Misses caveman's actual value (cost) | 4, 7 |
| Single budget for whole sweep, no per-task cap | One runaway task burns budget | 6 |
| Buffered writes | Crash loses results | 6 |
| Reports without limitations | Propaganda | 9 |
| Treating refusals as errors | Lose information | 4 |
| Inspecting only final answer | Miss trajectory differences | 4, 8 |

---

## ✅ Phase Completion Checklist

- [ ] Public GitHub repo with `agent-harness/`, ≥80% test coverage
- [ ] ≥50 tasks across 5 categories with pinned fixtures
- [ ] 3-arm definitions verified end-to-end (Lab 3.2)
- [ ] All trajectory scorers + property scorers unit-tested
- [ ] Judge agent calibrated to κ ≥ 0.6 (with CI) on ≥50 human grades, iteration count disclosed
- [ ] Runner handles 900 runs with budget cap, retries, resumability
- [ ] Full 900-run sweep completed; results.jsonl committed
- [ ] Report with ≥3 charts, McNemar's, failure clusters, cost analysis, limitations
- [ ] Reproduction documented in `docs/how_to_reproduce.md`; tested
- [ ] Bonus: findings filed upstream — an issue/PR to the agent CLI you tested, or to an eval framework you used (recommended; Phase 8 M4 builds on it)
- [ ] I can defend each of the 8 reviewer questions from Module 9
- [ ] My harness scores the trajectory/process (Agent-as-a-Judge), not just the end state
- [ ] My capstone ships a model/eval card + a quality-bar/SLO policy traced to NIST/ISO

All yes? → [Phase 6 — Production Infrastructure](./phase-06-production-infra.md)

---

## 👨‍🏫 Instructor Notes

### Pacing for a 5-week cohort

- **Week 1:** Modules 1-3 (architecture → tasks → arms). Mid-week milestone: smoke run of 1 task × 3 arms with visible difference.
- **Week 2:** Modules 4-5 (trajectory + end-state + judge). Judge calibration day is sacred — block 4 hours.
- **Week 3:** Modules 6-7 (orchestration + reporting). Big debug week.
- **Week 4:** Module 8 — the full sweep runs overnight. Day-after analysis is the fun.
- **Week 5:** Module 9 + capstone polish + peer reviews.

### Common blockers

| Blocker | Where | Unblock |
|---|---|---|
| Arm injection appears not to work | Module 3 | Have student diff actual prompts sent to model |
| Judge calibration stuck at 0.5 | Module 5 | Rewrite rubric with anchors; switch judge model |
| Runner deadlocks | Module 6 | Reduce concurrency to 1; debug serially |
| Out of API budget mid-sweep | Module 8 | Pre-flight budget estimate; per-task budget cap |
| Report reads like a vibe check | Module 9 | Force the 8-question pre-mortem |

### Demo tips for video

- **Module 3 demo (arm injection):** show treatment output side-by-side with control on the same task. The visible difference *is* the proof.
- **Module 5 demo (judge calibration):** show 5 cases where your hand-grade differs from the judge. Iterate the rubric live. Recalibrate. The drama is the lesson.
- **Module 8 demo (overnight sweep):** speed-run the smoke; explain what's happening; then "cut to the morning" with the full results loaded.

### Grading rubric

90/100 to pass. Below 90 returns for one revision; failure to deliver after blocks Phase 6.

---

**You're ready when:** a senior engineer reads your REPORT.md and says "I could ship a recommendation from this."

→ [Phase 6 — Production Infrastructure](./phase-06-production-infra.md)
