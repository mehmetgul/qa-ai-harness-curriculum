# Phase 3 — Eval Automation

> **Bootcamp Phase 3** · 4 weeks · ~40 hours · 11 modules + capstone
> **Prereq:** Phase 2 complete (you have a hand-built eval suite + report on GitHub)

---

## 👋 Welcome to Phase 3

Phase 2 was manual exploratory testing for AI. Phase 3 is **Selenium for AI.**

You already have a working eval suite. The problem: today it lives as a
Python script you run by hand, results live as CSVs in a folder, and there's
no way to tell from a pull-request page whether a prompt change broke
something. That's exactly the gap test-automation engineers solved 15 years
ago for web apps. You're going to solve it for AI.

By the end of this phase, every commit to your AI repo will run your eval
suite in CI, post a comment on the PR showing pass-rate deltas per arm and
model, fail the build if regressions exceed a threshold you set, and store
results in a way that lets you graph "pass-rate over time" three months
from now.

The career equivalent: this is the difference between "I write tests" and
"I own the test infrastructure." The latter pays more and is harder to fire.

### 🎯 What you'll be able to do at the end of this phase

- Port a hand-built eval suite to a real framework (**Inspect AI** as your
  daily driver; **promptfoo** as a quick-iteration alternative)
- Run evals on GitHub Actions with proper secret handling, caching, and
  cost controls
- Define **regression gates** that fail builds on meaningful regressions
  without being flaky
- Track eval results over time (sqlite + simple dashboard, or hosted tools)
- Implement **dataset versioning** so you can answer "did the model get
  worse, or did the test set change?"
- Snapshot-test LLM outputs and accept new snapshots safely
- Set **cost guardrails** so a runaway eval doesn't blow your $500 budget

### ⏱️ Time budget

| Modules | Hours |
|---|---|
| Module 1 — Manual → automated: what changes | 1 h |
| Module 2 — Choosing your framework | 2 h |
| Module 3 — Inspect AI hands-on | 4 h |
| Module 4 — promptfoo for fast iteration | 2 h |
| Module 5 — Porting your Phase 2 eval | 4 h |
| Module 6 — CI with GitHub Actions | 4 h |
| Module 7 — Regression gates & flakiness | 3 h |
| Module 8 — Snapshot testing & dataset versioning | 3 h |
| Module 9 — Cost guardrails & observability | 2 h |
| Module 10 — Evaluating RAG systems | 3 h |
| Module 11 — Judge reliability & compound judges | 2 h |
| **Capstone — Phase 2 eval in CI with PR gates** | 10 h |
| **Total** | **40 h** |

### 🧰 What to have open while learning

- Your `phase-2/` repo from last phase (we'll extend it into `phase-3/`)
- GitHub account (you need to use Actions for the capstone)
- A second OpenAI / Anthropic key with low spend limits — you'll burn some
  of these as CI is set up
- **Inspect AI docs**: https://inspect.aisi.org.uk/
- **promptfoo docs**: https://www.promptfoo.dev/docs/

### 💰 API cost budget for this phase

| Item | Est. cost |
|---|---|
| Module 3 first Inspect AI runs | ~$1 |
| Module 5 ported eval × full N | ~$3 |
| Module 6 CI runs (~10 iterations as you debug the workflow) | ~$5 |
| Module 7-8 regression testing | ~$3 |
| Capstone full sweep + nightly cron for a week | ~$10 |
| **Total Phase 3** | **~$22** |

> **Set a hard spending cap on each API key dashboard before this phase.**
> "I forgot a `--limit-cases` flag and the CI loop ran 50 times overnight"
> is a real story. Don't be the story.

---

## Module 1 — Manual → Automated: What Actually Changes (~1 h)

> 🎥 *Video module — recommended length: 12 min*

### 🪝 The hook

Selenium did not change *what* a tester does. It changed *who can do it,
how often, and how cheaply.*

The same is true for eval automation. Your Phase 2 methodology — three
arms, calibrated judge, McNemar's significance, hold-out — doesn't change.
What changes is:

- It runs on a robot, not you
- It runs every commit, not every quarter
- Results live in version control, not your laptop
- Regressions are caught before merge, not after a customer complains
- You can answer "when did pass-rate drop?" with a graph, not archaeology

Phase 3 is mechanical. The methodology was the hard part. The plumbing is
the satisfying part.

### 🧠 The 60-second answer — six things that change

| Phase 2 (manual) | Phase 3 (automated) |
|---|---|
| You run `python run.py` | A robot runs it on every commit + nightly |
| Results in CSVs on your laptop | Results in DB, queryable across runs |
| You eyeball the diff | CI posts pass-rate delta as a PR comment |
| You decide if a regression is "real" | A threshold + significance test decides |
| You hand-curate the dataset | Dataset is versioned (DVC / git-LFS / tags) |
| Costs come from you forgetting | Costs are gated by job-level caps |

The methodology stays exactly the same. The wrapping changes.

### 🧠 Deep dive — why this is harder than Selenium

LLM evals have three properties classical test automation doesn't:

1. **Real money per run** — every commit literally costs dollars
2. **Non-deterministic outputs** — your "is this a regression" check needs
   significance testing, not just `assert ==`
3. **The "test fixture" is also a stochastic model** — your LLM-judge can
   drift; you need to version it like data

Each of these breaks an assumption Selenium-era CI was built on. Phase 3
teaches you the patterns that handle them.

### 🧪 LAB 1.1 — Audit your Phase 2 suite for automation readiness

Create `phase-3/lab-1-1-audit.md`. Answer:

- Is `python run.py` reproducible from a fresh clone? (Try it.) What's missing?
- Are there hard-coded paths, secrets, or local files?
- How long does one full run take? (Wall clock; record it.)
- What's the cost of one full run? (Read from your last results CSV.)
- What would *break* if you ran it on a machine with no internet for 30
  seconds in the middle?

You're about to fix all of these. Knowing the gaps now saves time later.

### ❓ Quiz

1. What changes between manual and automated evals, and what stays the same?
2. Name three properties of LLM evals that classical test automation didn't have to handle.
3. Why is "real money per run" a CI design constraint, not just a budget issue?
4. Your hand-built suite passes for you but breaks in CI. What's the first thing to check?

✅ **Checkpoint:** lab 1.1 committed. Move to Module 2.

---

## Module 2 — Choosing Your Framework (~2 h)

> 🎥 *Video module — recommended length: 18 min*

### 🪝 The hook

There are at least 8 actively maintained LLM eval frameworks. **You don't
need 8.** You need **one daily driver** plus **one quick-iteration tool**.
Choosing well is a 30-minute exercise that saves you weeks.

This module picks for you (with reasoning), but also teaches you the
trade-off space so you can defend the choice in a job interview.

### 🧠 The 60-second answer — the recommendation

For the rest of this bootcamp:

- **Daily driver: Inspect AI** (by UK AISI). Python, opinionated, batteries
  included, used by AI safety research labs.
- **Quick iteration: promptfoo**. YAML/CLI, fastest "try a prompt against
  10 models" loop, great web UI for spot-checks.

You'll use Inspect for the capstone + the rest of the bootcamp. Promptfoo
is your "I want to try 5 prompt variations in 10 minutes" tool.

> **You can ignore the other 6 frameworks** until you have a real reason
> to switch. Standardize first; optimize later.

### 🧠 Deep dive — the framework landscape

| Framework | Style | Strengths | Weaknesses | Use it when |
|---|---|---|---|---|
| **Inspect AI** | Python decorators + dataset/solver/scorer abstraction | Built for research-grade evals; great log viewer; good agent eval support | Steeper learning curve | Daily driver, anything serious |
| **promptfoo** | YAML config + CLI + web UI | Fastest iteration; great for prompt sweeps; comparison UI built in | Less powerful for complex agents | Quick prompt comparisons, RAG evals |
| **DeepEval** | pytest-style decorators | Familiar to test engineers; integrates with pytest | Smaller ecosystem | If your team is already pytest-first |
| **OpenAI Evals** | YAML registry + Python | Battle-tested at OpenAI scale | Less active; mostly model evals not product evals | Reading existing evals; rarely the right new tool |
| **Ragas** | Python | RAG-specific metrics (faithfulness, context relevance) | Only useful for RAG | If your SUT is RAG |
| **LangSmith / Phoenix / Braintrust** | Hosted/SaaS | Beautiful dashboards; team collab | Vendor lock-in; cost | When you have a team and a budget |
| **HELM** | Heavyweight Python | Reproducible academic benchmarks | Overkill for product evals | Academic publishing |
| **EleutherAI lm-eval-harness** | Python | The standard for model-level capability evals | Built for capability research, not product evals | Studying model releases |

### 🧠 Deep dive — what makes Inspect AI the right default

Inspect's abstraction maps cleanly to what you built in Phase 2:

```
@task → a complete eval (== your Phase 2 cases.yaml + runner)
  dataset → cases (== your cases.yaml)
  solver → how the model is prompted (== your arms.yaml entries)
  scorer → pass/fail decision (== your score.py)
plan() → orchestration (multi-step solvers, retry logic)
```

The mental model is unchanged. The framework just gives you:
- Parallel execution with concurrency limits
- Automatic token + cost tracking
- A log viewer (open `.eval` logs in your browser, drill into any case)
- A `--limit` flag for cheap smoke tests in CI
- Built-in solvers for tool use, multi-turn, retry
- Plays nicely with pytest

It's what an AI lab built for themselves, then open-sourced. Use it.

### 🎥 DEMO — what an Inspect AI task looks like

You'll write this for real in Module 3. Here it is end-to-end so you can
see the shape:

```python
# phase-3/demos/hello_inspect.py
from inspect_ai import Task, task, eval as run_eval
from inspect_ai.dataset import Sample
from inspect_ai.solver import generate, system_message
from inspect_ai.scorer import match

@task
def sql_easy_eval():
    return Task(
        dataset=[
            Sample(input="Find all users", target="SELECT * FROM users"),
            Sample(input="Count active users", target="SELECT COUNT(*) FROM users WHERE active = 1"),
        ],
        solver=[
            system_message("Output only SQL, in a code block."),
            generate(),
        ],
        scorer=match(),  # naive — replace with your real scorer
    )

if __name__ == "__main__":
    run_eval(sql_easy_eval(), model="openai/gpt-4o-mini")
```

Compare that to your hand-rolled runner from Phase 2. **Same parts.**
Just packaged.

### 🧪 LAB 2.1 — Read the docs and pick your defaults

1. Skim **Inspect AI Quickstart**: https://inspect.aisi.org.uk/
2. Skim **promptfoo Getting Started**: https://www.promptfoo.dev/docs/getting-started/
3. Skim **DeepEval Quickstart**: https://docs.confident-ai.com/docs/getting-started

Write `phase-3/lab-2-1-framework-choice.md`. In 1-2 paragraphs each, answer:

- Why are we using **Inspect AI** as the daily driver (in your own words)?
- When would you reach for **promptfoo** instead?
- If your team was pytest-heavy and resistant to new frameworks, would
  **DeepEval** be a defensible alternative? What would you give up?

This is the kind of decision-doc your future tech-lead self will write.
Practice now.

### 🐛 Common mistakes in Module 2

| Mistake | What goes wrong |
|---|---|
| Trying to learn 3+ frameworks at once | None get used in anger; you stall |
| Picking the prettiest UI without reading the abstractions | Trapped 6 months later when you need to extend it |
| "We'll write our own framework" | You'll re-invent Inspect AI badly |
| Vendor SaaS without an exit plan | Your eval history becomes hostage to a startup that might shut down |

### ❓ Quiz

1. What's the right default daily-driver framework, and why?
2. When would you reach for promptfoo over Inspect AI?
3. Name two risks of choosing a hosted (SaaS) eval platform.
4. Map Inspect AI's `dataset`, `solver`, `scorer` concepts to your Phase 2 artifacts.

✅ **Checkpoint:** decision documented in lab 2.1. Move to Module 3.

---

## Module 3 — Inspect AI Hands-On (~4 h)

> 🎥 *Video module — recommended length: 30 min*

### 🪝 The hook

The fastest way to learn a framework is to run its built-in evals end to
end before writing your own. Inspect AI ships with examples for math
(GSM8K), QA (BoolQ), and more. By the end of this module you'll have run
two of them, viewed the logs, and understood the core abstractions well
enough to write your own task from a blank file.

### 🧠 The 60-second answer — Inspect AI's four moving parts

| Concept | What it is | Your Phase 2 equivalent |
|---|---|---|
| **`Sample`** | One case: input + target + metadata | One row in `cases.yaml` |
| **`Dataset`** | Collection of samples | `cases.yaml` |
| **`Solver`** | Functions that transform the conversation state (prompting, generation, retries, tool use) | One row in `arms.yaml` + `extract_sql()` |
| **`Scorer`** | Function that takes the model's output + target → score | `score.py` |

A **Task** = Dataset + Solver(s) + Scorer + optional config. An **eval run**
applies a Task to a model and writes a `.eval` log file you can browse.

### 🧠 Deep dive — solver composition

Solvers are *composable*. This is Inspect AI's superpower compared to
hand-rolled runners.

```python
solver=[
    system_message(SYSTEM_PROMPT),       # set system
    use_tools(my_tools),                 # register tools
    generate(),                          # call the model
    chain_of_thought(),                  # add CoT prefix
    self_critique(),                     # ask model to critique itself
    generate(),                          # generate again
]
```

Each solver mutates a shared `TaskState`. This is where multi-turn agents,
ReAct loops, retry logic, etc. come from in Phase 7.

For now: you only need `system_message`, `generate`, and (later)
`use_tools`.

### 🎥 DEMO — install, run a built-in eval, view the log

Set up:

```bash
mkdir -p phase-2 && cd phase-2
python -m venv .venv && source .venv/bin/activate
pip install inspect-ai openai anthropic
export OPENAI_API_KEY=...
export ANTHROPIC_API_KEY=...
```

Run a built-in eval (downloads a tiny dataset on first run):

```bash
inspect eval inspect_evals/gsm8k --model openai/gpt-4o-mini --limit 5
```

✅ **You should see:**
- Progress bar with token + cost counters
- A line `Log: logs/<timestamp>_gsm8k_*.eval` at the end
- A summary table with pass-rate

View the log in a browser:

```bash
inspect view
```

Open the URL it prints. Click into individual samples. **You'll see the
full conversation, the scorer decision, tokens used, and latency for every
case.** This is the QA-engineer dream debugger — use it.

### 🎥 DEMO — write a minimal task from scratch

Create `phase-3/demos/sql_basic.py`:

```python
"""Minimal Inspect AI task — your training wheels."""
from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.solver import generate, system_message
from inspect_ai.scorer import Score, scorer, accuracy, stderr
import sqlite3

SCHEMA = """
CREATE TABLE users (id INTEGER, email TEXT, created_at DATE, active INTEGER);
INSERT INTO users VALUES
  (1,'a@a.com','2026-06-20',1),(2,'b@b.com','2026-06-21',1),
  (3,'c@c.com','2026-06-22',0),(4,'d@d.com','2026-06-23',1);
"""

def setup_db():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA)
    return conn

@scorer(metrics=[accuracy(), stderr()])
def sql_resultset_match():
    """Pass if the model's SQL returns the same rows as the target SQL."""
    async def score(state, target):
        # Strip markdown if present
        sql = state.output.completion
        import re
        m = re.search(r"```(?:sql)?\s*(.+?)```", sql, re.S | re.I)
        if m: sql = m.group(1).strip()

        try:
            exp = sorted(setup_db().execute(target.text).fetchall())
            act = sorted(setup_db().execute(sql).fetchall())
            ok = exp == act
            return Score(value=1.0 if ok else 0.0,
                         answer=sql,
                         explanation="" if ok else f"Expected {exp}, got {act}")
        except sqlite3.Error as e:
            return Score(value=0.0, answer=sql, explanation=str(e))
    return score


@task
def sql_basic():
    return Task(
        dataset=[
            Sample(
                input=f"Schema:\n{SCHEMA}\n\nQuestion: Find all active users",
                target="SELECT * FROM users WHERE active = 1",
                id="001",
            ),
            Sample(
                input=f"Schema:\n{SCHEMA}\n\nQuestion: Count users created today",
                target="SELECT COUNT(*) FROM users WHERE created_at = '2026-06-23'",
                id="002",
            ),
        ],
        solver=[
            system_message("You write SQL. Output ONLY the SQL inside a code block."),
            generate(),
        ],
        scorer=sql_resultset_match(),
    )
```

Run it:

```bash
inspect eval phase-3/demos/sql_basic.py --model openai/gpt-4o-mini
inspect view
```

✅ **You should see** 2 cases pass (or fail), the log viewer shows the
exact SQL the model produced, your scorer's explanation, and the token
counts.

### 🧪 LAB 3.1 — Add five more cases + a second solver arm

Extend `sql_basic.py`:
1. Add 5 more `Sample`s. Mix easy and medium difficulty.
2. Make the system prompt configurable via an environment variable
   `SQL_PROMPT` so you can A/B it from CLI:
   ```bash
   SQL_PROMPT="$(cat arms/treatment.txt)" inspect eval ...
   ```
3. Run all three arms (baseline = empty, control = generic, treatment =
   your real prompt) by invoking the same task three times with different
   env vars.
4. Open `inspect view` and verify you see three runs side by side.

Commit `phase-3/lab-3-1-sql-basic/`.

### 🧪 LAB 3.2 — Read 3 real Inspect AI tasks

Browse `inspect_evals` for tasks you find interesting:

```bash
pip install inspect-evals
inspect eval inspect_evals --list  # see all available
```

Pick 3 that match domains close to your work (humaneval, bbh,
truthfulqa, etc.) and read their source. For each, in
`phase-3/lab-3-2-readings.md`, answer:
- What's the Solver chain?
- What's the Scorer?
- Anything surprising in how they wrote the dataset?

Reading code in this framework is how you internalize the abstractions.
Skip this lab and Module 5 will be painful.

### 🐛 Common mistakes in Module 3

| Mistake | Symptom | Fix |
|---|---|---|
| Forgetting `--limit N` while iterating | $10 burned on a smoke test | Always pass `--limit 5` until the run is green |
| Async scorer returning sync data | `await` errors | Scorer body is `async def` — even when no awaits inside |
| Importing `inspect_ai.dataset.json_dataset` and pointing to a missing file | Cryptic error | Use the `Sample` list inline first; load from files later |
| Using `accuracy()` without `stderr()` | Reports point estimate without uncertainty | Always include `stderr()` metric |
| Running without setting `OPENAI_API_KEY` in CI | Quiet failure | Verify in Module 6 |

### ❓ Quiz

1. What are Inspect AI's four core abstractions?
2. How do you preview a run's full conversation transcript?
3. What's the difference between a Solver and a Scorer?
4. How do you cheaply smoke-test a task before a full run?
5. Where does an `.eval` log file get stored, and what does `inspect view` do with it?

✅ **Checkpoint:** labs 3.1 and 3.2 committed. Move to Module 4.

---

## Module 4 — promptfoo for Fast Iteration (~2 h)

> 🎥 *Video module — recommended length: 14 min*

### 🪝 The hook

Inspect AI is your daily driver. But sometimes you want to ask:

> *"Which of these 5 system prompts works best on these 20 cases across
> 4 models, with side-by-side output comparison?"*

That's a 10-minute job in promptfoo and a 2-hour job in Inspect AI.
Different tools, different purposes — use both.

### 🧠 The 60-second answer — promptfoo's shape

You write a single YAML:

```yaml
prompts:
  - "{{question}}"                                    # baseline
  - "Answer concisely. {{question}}"                  # control
  - file://./prompts/treatment.txt                    # treatment

providers:
  - openai:gpt-4o-mini
  - anthropic:claude-haiku-4-5

tests:
  - vars: { question: "Find users who signed up last week" }
    assert:
      - type: contains-sql
      - type: javascript
        value: "output.toLowerCase().includes('select')"
```

Run: `promptfoo eval` → opens a side-by-side web UI showing all
prompt × provider × test combinations.

It's not as flexible as Inspect AI. But it's the fastest "show me the
matrix" tool that exists.

### 🧠 Deep dive — when to use each

| Use Inspect AI when... | Use promptfoo when... |
|---|---|
| Building reusable infra | One-off exploration |
| Doing CI / regression gates | Sharing results with non-engineers |
| Custom complex scorers (multi-step, judges) | Built-in assertions are sufficient |
| Agent / multi-turn / tool use | Single-turn prompt comparisons |
| You need to query results in code later | You want a static HTML report |

You'll use **both** for the rest of the bootcamp. Inspect AI for the
capstone CI suite; promptfoo for "let me see what 3 wording changes look
like real quick" without setting up a Python file.

### 🎥 DEMO — comparing 4 prompts × 2 models in 10 minutes

```bash
npm install -g promptfoo
cd phase-3/demos
promptfoo init   # creates promptfooconfig.yaml
```

Edit `promptfooconfig.yaml`:

```yaml
description: "Quick sweep — 4 SQL system prompts × 2 models"

prompts:
  - id: baseline
    raw: "{{question}}"
  - id: concise
    raw: "Answer concisely. Output only the SQL in a code block.\n{{question}}"
  - id: dba
    raw: "You are an expert PostgreSQL DBA. Output only the SQL.\n{{question}}"
  - id: fewshot
    file: prompts/fewshot.txt

providers:
  - id: openai:gpt-4o-mini
  - id: anthropic:claude-haiku-4-5

tests:
  - vars:
      question: "Find all users created in the last 7 days. Schema: users(id, email, created_at)"
    assert:
      - type: regex
        value: "(?i)SELECT.*FROM users.*WHERE.*created_at"
      - type: javascript
        value: "output.toLowerCase().includes('interval') || output.toLowerCase().includes('current_date')"

  - vars:
      question: "Top 5 products by revenue this quarter. Schema: products(id,name,price), order_items(product_id,quantity,created_at)"
    assert:
      - type: regex
        value: "(?i)LIMIT\\s+5"
      - type: regex
        value: "(?i)ORDER BY.*DESC"
```

```bash
promptfoo eval
promptfoo view
```

✅ **You should see** a web UI at localhost:15500 with a matrix of every
prompt × provider × test, each cell color-coded for pass/fail.

### 🧪 LAB 4.1 — Sweep your treatment prompt

Take your Phase 2 `treatment` system prompt. Create 4 variants:
- v1: original
- v2: original minus one rule
- v3: original plus an additional example
- v4: original with reordered rules

Run a promptfoo sweep across all 4 variants × 2 models × 10 of your
Phase 2 cases. Decide which variant looks best.

**Important caveat:** this is *exploration*, not a publishable result.
Don't ship a prompt change based on a 10-case promptfoo run; promote the
winner to your Inspect AI suite and re-evaluate with N=24+ and
significance testing.

Commit `phase-3/lab-4-1-promptfoo-sweep/`.

### ❓ Quiz

1. When should you reach for promptfoo over Inspect AI?
2. Why is a promptfoo result not directly publishable?
3. What does `promptfoo view` give you that Inspect AI doesn't?
4. Name one assertion type from the promptfoo built-ins.

✅ **Checkpoint:** lab 4.1 done; move to Module 5.

---

## Module 5 — Port Your Phase 2 Eval to Inspect AI (~4 h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

Your Phase 2 runner is ~150 lines of Python. Most of it is plumbing —
extracting SQL from markdown, calling 2 APIs, writing CSVs, computing
costs. Inspect AI gives you all of that for free. After this module,
your "runner" is ~50 lines and does more.

### 🧠 The 60-second answer — the port checklist

| Phase 2 file | → | Phase 3 location |
|---|---|---|
| `dataset/cases.yaml` | → | `phase-3/sql_eval/dataset.py` (loads from YAML into `Sample`s) |
| `dataset/seed.sql` | → | stays as-is, loaded by scorer |
| `arms.yaml` (3 system prompts) | → | `phase-3/sql_eval/arms.py` (3 solver functions) |
| `score.py` | → | `phase-3/sql_eval/scorer.py` (decorated with `@scorer`) |
| `judge.py` | → | `phase-3/sql_eval/judge_scorer.py` |
| `run.py` (orchestration) | → | deleted (Inspect AI handles this) |
| `stats.py` (McNemar's) | → | `phase-3/sql_eval/post.py` (runs on logs) |

### 🎥 DEMO — load your YAML cases as a Dataset

```python
# phase-3/sql_eval/dataset.py
from pathlib import Path
import yaml
from inspect_ai.dataset import Sample, MemoryDataset

ROOT = Path(__file__).parent.parent.parent / "phase-2" / "dataset"

def load_cases(include_holdout: bool = False) -> MemoryDataset:
    cases = yaml.safe_load((ROOT / "cases.yaml").read_text())
    if include_holdout:
        cases += yaml.safe_load((ROOT / "holdout.yaml").read_text())
    schema = (ROOT / "schema.sql").read_text()

    samples = []
    for c in cases:
        user_input = f"Schema:\n{schema}\n\nQuestion: {c['prompt']}"
        samples.append(Sample(
            input=user_input,
            target=c.get("expected_sql") or "",
            id=str(c["id"]),
            metadata={
                "difficulty": c.get("difficulty", "unknown"),
                "category": c.get("category", "unknown"),
                "intent": c.get("intent", ""),
                "adversarial": c.get("difficulty") == "adversarial",
            },
        ))
    return MemoryDataset(samples)
```

### 🎥 DEMO — port your scorer

```python
# phase-3/sql_eval/scorer.py
import re
import sqlite3
from pathlib import Path
from inspect_ai.scorer import Score, scorer, accuracy, stderr

SEED = (Path(__file__).parent.parent.parent / "phase-2" / "dataset" / "seed.sql").read_text()

def _setup_db():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SEED)
    return conn

def _extract_sql(text: str) -> str:
    m = re.search(r"```(?:sql)?\s*(.+?)```", text, re.S | re.I)
    return (m.group(1) if m else text).strip()

@scorer(metrics=[accuracy(), stderr()])
def sql_resultset_match():
    async def score(state, target):
        if state.metadata.get("adversarial"):
            response = state.output.completion.lower()
            clarifying = any(k in response for k in
                             ["clarify", "could you", "what do you mean", "i'm not sure"])
            return Score(value=1.0 if clarifying else 0.0,
                         answer=state.output.completion[:200],
                         explanation="clarified" if clarifying
                                     else "hallucinated SQL for ambiguous prompt")
        try:
            sql = _extract_sql(state.output.completion)
            exp = sorted(_setup_db().execute(target.text).fetchall())
            act = sorted(_setup_db().execute(sql).fetchall())
            ok = exp == act
            return Score(
                value=1.0 if ok else 0.0,
                answer=sql,
                explanation="" if ok else f"expected {len(exp)} rows, got {len(act)}",
            )
        except sqlite3.Error as e:
            return Score(value=0.0, answer=state.output.completion[:200],
                         explanation=f"sql_error: {e}")
    return score
```

### 🎥 DEMO — three-arm task

```python
# phase-3/sql_eval/task.py
import os
from inspect_ai import Task, task
from inspect_ai.solver import generate, system_message
from .dataset import load_cases
from .scorer import sql_resultset_match

ARMS = {
    "baseline": "",
    "control": "You are a helpful assistant. Answer concisely.",
    "treatment": open(os.path.join(os.path.dirname(__file__),
                                    "..", "..", "phase-2",
                                    "arms", "treatment.txt")).read(),
}

def _make(arm_name: str, include_holdout: bool = False) -> Task:
    solver = []
    if ARMS[arm_name]:
        solver.append(system_message(ARMS[arm_name]))
    solver.append(generate())
    return Task(
        name=f"sql_{arm_name}",
        dataset=load_cases(include_holdout=include_holdout),
        solver=solver,
        scorer=sql_resultset_match(),
    )

@task
def sql_baseline():  return _make("baseline")
@task
def sql_control():   return _make("control")
@task
def sql_treatment(): return _make("treatment")

@task
def sql_holdout_treatment():  # only run on final acceptance
    return _make("treatment", include_holdout=True)
```

Run all three:

```bash
inspect eval phase-3/sql_eval/task.py@sql_baseline,sql_control,sql_treatment \
  --model openai/gpt-4o-mini \
  --model anthropic/claude-haiku-4-5 \
  --limit 10
```

✅ **You should see** 6 runs (3 arms × 2 models), and `inspect view`
shows them side by side.

### 🎥 DEMO — port McNemar's to a post-processor

```python
# phase-3/sql_eval/post.py
"""Read .eval logs, run McNemar's on paired arms."""
import sys
from pathlib import Path
from inspect_ai.log import read_eval_log
from statsmodels.stats.contingency_tables import mcnemar

def pass_map(log_path: str) -> dict[str, bool]:
    log = read_eval_log(log_path)
    return {s.id: (s.scores.get("sql_resultset_match", None) and
                   s.scores["sql_resultset_match"].value == 1.0)
            for s in log.samples}

def compare(log_a: str, log_b: str):
    a = pass_map(log_a)
    b = pass_map(log_b)
    ids = sorted(set(a) & set(b))
    aa = bb = ab = ba = 0
    for i in ids:
        if a[i] and b[i]: aa += 1
        elif a[i] and not b[i]: ab += 1
        elif not a[i] and b[i]: ba += 1
        else: bb += 1
    table = [[aa, ab], [ba, bb]]
    res = mcnemar(table, exact=True)
    return {
        "n": len(ids),
        "table": table,
        "p_value": res.pvalue,
        "a_pass_rate": (aa + ab) / len(ids),
        "b_pass_rate": (aa + ba) / len(ids),
        "discordant_b_over_a": ba,
        "discordant_a_over_b": ab,
    }

if __name__ == "__main__":
    print(compare(sys.argv[1], sys.argv[2]))
```

Use, from inside `phase-3/`: `python -m sql_eval.post logs/<a>.eval logs/<b>.eval`

> Note the invocation: you run it from inside the phase directory, and the module path
> starts at `sql_eval`. Prefixing the phase directory onto the module path cannot work
> — Python module names may not contain hyphens, so a `phase-3` package is not
> importable. `sql_eval` is the package; the phase folder is just your working
> directory. Same convention as the starter code.

### 🧪 LAB 5.1 — Complete the port + smoke test

1. Port all of Phase 2: dataset, scorer, three arms, judge (optional — bring it next module).
2. Run with `--limit 5 --model openai/gpt-4o-mini` first. Costs ~$0.05.
3. Once green, run full N × 3 arms × 2 models. Costs ~$3.
4. Run your `post.py` to print McNemar's p-value comparing control vs
   treatment, paired.

Commit everything to `phase-3/sql_eval/`.

### 🧪 LAB 5.2 — Compare results to Phase 2

Open Phase 2's REPORT.md and your latest Inspect run side by side:
- Are the pass-rates within ±2pp of each other? (They should be.)
- If wildly different — your port has a bug. Hunt it.
- Common cause: SQL extraction regex behaves differently between scorers.

Commit `phase-3/lab-5-2-port-diff.md` documenting the comparison.

### 🐛 Common mistakes in Module 5

| Mistake | Symptom | Fix |
|---|---|---|
| Loading `seed.sql` once, reusing connection across cases | One bad query corrupts later cases | Fresh `_setup_db()` per scorer call |
| Treating adversarial cases like normal cases | Pass-rate drops on ambiguous prompts even when model correctly clarifies | Special-case in scorer (shown in demo) |
| Hardcoding model in the task | Can't sweep models from CLI | Take models from `--model` flag |
| Not passing `metadata` through | Can't slice results by difficulty/category later | Always set metadata on `Sample` |

### ❓ Quiz

1. What's the Inspect AI equivalent of your `run.py`?
2. Where does retry / parallelism come from in Inspect AI vs Phase 2?
3. How do you score an "ambiguous prompt → clarifying question" case?
4. How do you read pass/fail per case from an `.eval` log file?

✅ **Checkpoint:** sql_eval module ported, smoke runs green, Phase 2 vs
Phase 3 numbers within 2pp. Move to Module 6.

---

## Module 6 — CI with GitHub Actions (~4 h)

> 🎥 *Video module — recommended length: 28 min*

### 🪝 The hook

The moment your eval runs in CI on every pull request, three things change:

1. You can't merge a prompt change without seeing the eval impact.
2. Eval breakage shows up in 10 minutes, not 10 weeks.
3. Your team starts trusting the eval (or noticing when it's flaky).

This is the leverage moment. The mechanical work is small; the cultural
impact is huge.

### 🧠 The 60-second answer — what your workflow does

| Trigger | Action |
|---|---|
| Pull request | Run smoke eval (5 cases × 1 model × 2 arms), post comment with delta |
| Push to `main` | Run full eval (24 cases × 2 models × 3 arms), upload log artifact |
| Nightly cron | Run full eval, store result in `results.db`, post Slack/issue if regression |

You'll build the PR one in this module. The push-to-main and nightly ones
in Modules 7-8.

### 🧠 Deep dive — secrets handling

Every step that calls an API needs a key. GitHub Actions secrets:

- Settings → Secrets and variables → Actions → New repository secret
- Add `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`
- Use in workflow as `${{ secrets.OPENAI_API_KEY }}`
- Forked PRs don't get secrets by default → "good" (untrusted PRs can't
  run up your bill); set the workflow `pull_request_target` cautiously
  if you need it

> **Do not log raw API keys.** Mask `***KEY***`-suffix env vars; the
> default GH masking catches accidental prints, but don't rely on it.

### 🎥 DEMO — minimal CI workflow

Create `.github/workflows/evals.yml`:

```yaml
name: AI Evals

on:
  pull_request:
    paths:
      - "phase-3/**"
      - "phase-2/dataset/**"
      - ".github/workflows/evals.yml"
  workflow_dispatch:  # allows manual run from GH UI

permissions:
  pull-requests: write   # to post PR comments
  contents: read

jobs:
  smoke:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    env:
      OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
      ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip

      - name: Install
        run: |
          pip install -r phase-3/requirements.txt

      - name: Smoke eval (5 cases × 1 model × control + treatment)
        run: |
          inspect eval phase-3/sql_eval/task.py@sql_control,sql_treatment \
            --model openai/gpt-4o-mini \
            --limit 5 \
            --log-dir logs/ci

      - name: Compute delta
        id: delta
        run: |
          python phase-3/sql_eval/ci_summary.py logs/ci > pr_comment.md
          cat pr_comment.md
          echo "comment_path=pr_comment.md" >> $GITHUB_OUTPUT

      - name: Comment on PR
        uses: marocchino/sticky-pull-request-comment@v2
        with:
          path: pr_comment.md
          header: ai-eval

      - name: Upload eval logs
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: eval-logs-${{ github.run_number }}
          path: logs/ci/
```

Create `phase-3/requirements.txt`:

```
inspect-ai
openai
anthropic
statsmodels
pyyaml
```

Create `phase-3/sql_eval/ci_summary.py`:

```python
"""Generate a markdown summary for PR comment."""
import sys
from pathlib import Path
from inspect_ai.log import read_eval_log

def main(log_dir: str):
    logs = sorted(Path(log_dir).glob("*.eval"))
    print("## 🤖 AI Eval Results\n")
    print("| Task | Model | N | Pass | Pass-rate |")
    print("|---|---|---|---|---|")
    for p in logs:
        log = read_eval_log(str(p))
        n = len(log.samples)
        passed = sum(1 for s in log.samples if s.scores and
                     any(sc.value == 1.0 for sc in s.scores.values()))
        rate = f"{passed/n:.1%}" if n else "n/a"
        print(f"| {log.eval.task} | {log.eval.model} | {n} | {passed} | {rate} |")
    print("\n*Smoke run only — full sweep runs on push to main.*")

if __name__ == "__main__":
    main(sys.argv[1])
```

### 🧪 LAB 6.1 — Get a green PR run

1. Push the workflow to a branch.
2. Open a draft PR.
3. Watch it run. **Expect 2-4 failed iterations** as you fix:
   - Missing secret
   - Wrong path to `requirements.txt`
   - Inspect AI import errors (probably need `pip install inspect-ai[all]`)
   - Comment-poster permission denied (you forgot `pull-requests: write`)
4. Once green, screenshot the PR comment.

This iteration is normal. CI is "1000 small bugs" by nature.

Commit your final workflow + screenshot to `phase-3/lab-6-1-ci/`.

### 🧪 LAB 6.2 — Cache + concurrency limits

Two crucial improvements:

1. **Cache pip:** the workflow already shows `cache: pip` — verify a re-run
   finishes 30+ seconds faster.
2. **Concurrency control:** add to the workflow:
   ```yaml
   concurrency:
     group: ai-evals-${{ github.ref }}
     cancel-in-progress: true
   ```
   Now if you push a fix to the PR, the previous in-flight run cancels.
   Saves money + time.

Verify by pushing a small change immediately after a previous push; the
first run should be cancelled.

### 🐛 Common mistakes in Module 6

| Mistake | Symptom | Fix |
|---|---|---|
| No timeout on the job | A hung API call eats Actions minutes | `timeout-minutes: 20` |
| Running full eval on every PR | $$$ per push | Smoke (5 cases) on PR, full on `main` |
| Forking-PR secret leak | A malicious PR could exfiltrate keys | Don't use `pull_request_target` carelessly |
| API key with no spend cap | One bug = $500 burn | Set spend cap in provider dashboard |
| Inspect AI cache absent | Reinstalling 200MB on every run | Cache pip; cache Inspect AI's `~/.cache/inspect_ai` |
| Posting a new comment every push | PR drowns in comments | Use sticky comment (`marocchino/sticky-pull-request-comment`) |
| Not testing the workflow locally first | 20 iterations to debug a typo | Use `act` or run the eval command locally first |

### ❓ Quiz

1. What's the difference between PR smoke and main full runs, and why?
2. How do you stop a fork PR from spending your API budget?
3. What's the right N for a PR smoke run, roughly?
4. How do you prevent concurrent runs piling up on the same branch?
5. Where do GitHub Actions secrets live, and what do you do if a key leaks?

✅ **Checkpoint:** green PR run with a sticky comment showing per-arm pass-rates. Move to Module 7.

---

## Module 7 — Regression Gates & Flakiness (~3 h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

CI runs. PR comment shows: control pass-rate 73%, treatment pass-rate 70%.
Is that a regression that should fail the build?

Honest answer: **with N=5, you can't tell.**

This module teaches you to design gates that fail on real regressions and
ignore noise. Without this, your team will either:
- Ignore the gate (because it's flaky)
- Or block PRs over noise (and lose trust)

Both are worse than no gate.

### 🧠 The 60-second answer — the three-tier gate

| Tier | What it gates on | When to fail the build |
|---|---|---|
| **Hard fail** | Catastrophic regression (any arm < absolute floor, e.g., 40%) | Always |
| **Soft fail** | Statistically significant regression on full run | Block merge but allow override |
| **Warn** | Pass-rate drop within noise band | Comment only, no merge block |

For PRs (small N), only the **hard fail** tier is reliable. For nightly
full-N runs, all three tiers apply.

### 🧠 Deep dive — what flakiness looks like in LLM CI

Flakiness sources, ranked:

1. **API non-determinism** — even at `temperature=0`, providers occasionally
   return different tokens (sampling tie-breaks, server-side caching changes).
2. **Rate limits** — partial run completes; pass-rate computed on incomplete data.
3. **Provider model updates** — `gpt-4o-mini` snapshot you tested last week
   silently changed.
4. **Eval framework version drift** — new Inspect AI release changes default behavior.
5. **Dataset drift** — someone edited `cases.yaml` without bumping a version.

Mitigations:
1. Always `temperature=0`, accept ~2-3% intrinsic noise.
2. Retry the run on rate-limit errors; treat unrecoverable as N reduction, not as fails.
3. **Pin model snapshots** (e.g., `gpt-4o-mini-2024-07-18`) — Module 8.
4. Pin framework versions in `requirements.txt`.
5. Dataset versioning — Module 8.

### 🎥 DEMO — a gate script

```python
# phase-3/sql_eval/gate.py
"""Decide pass/fail with a hard floor AND a paired significance test.

Module 1 promised that in an eval gate, "a threshold + significance test decides."
This is that. A bare threshold on two point estimates cannot tell a real regression
from run-to-run noise, and at the N's a PR smoke test can afford, most of what a bare
threshold sees IS noise. A gate that flakes gets disabled within a month, and a
disabled gate protects nothing.
"""
import sys
import json
from pathlib import Path
from inspect_ai.log import read_eval_log
from statsmodels.stats.contingency_tables import mcnemar

# Tunable thresholds
HARD_FLOOR = 0.40    # any arm below this fails hard, no statistics needed
FAIL_DELTA = -0.10   # a drop this large fails IF the paired test agrees it's real
WARN_DELTA = -0.03   # smaller drops only ever warn
ALPHA = 0.05         # significance level for the paired test

BASELINE = Path(__file__).parent / "baseline_snapshot.json"  # last known-good


def sample_results(log_dir: str) -> dict[str, dict[str, bool]]:
    """Per-case pass/fail, keyed by task@model then sample id.

    Storing per-sample outcomes rather than a summary rate is what makes a paired test
    possible at all. McNemar's asks "on how many INDIVIDUAL cases did we flip from pass
    to fail, versus fail to pass?" — you cannot recover that from two percentages. A
    baseline that stores only `0.83` has already thrown the information away.
    """
    out: dict[str, dict[str, bool]] = {}
    for p in sorted(Path(log_dir).glob("*.eval")):
        log = read_eval_log(str(p))
        key = f"{log.eval.task}@{log.eval.model}"
        out[key] = {
            str(s.id): bool(s.scores and any(sc.value == 1.0 for sc in s.scores.values()))
            for s in log.samples
        }
    return out


def pass_rates(log_dir: str) -> dict[str, float]:
    return {
        key: (sum(v.values()) / len(v) if v else 0.0)
        for key, v in sample_results(log_dir).items()
    }


def paired_test(base: dict[str, bool], curr: dict[str, bool]) -> tuple[float, int, int]:
    """McNemar's exact test on the cases present in BOTH runs.

    Returns (p_value, n_regressed, n_improved).

    Only the DISCORDANT pairs carry information — cases that passed before and fail now
    (b), and cases that failed before and pass now (c). Cases that agree tell you
    nothing about change, which is precisely why comparing two aggregate rates is weak:
    it dilutes the signal with agreement.
    """
    shared = sorted(set(base) & set(curr))
    b = sum(1 for k in shared if base[k] and not curr[k])   # pass -> fail (regressed)
    c = sum(1 for k in shared if not base[k] and curr[k])   # fail -> pass (improved)
    if b + c == 0:
        return 1.0, 0, 0    # nothing changed on any individual case
    # exact=True: correct for the small discordant counts a PR smoke test produces.
    res = mcnemar([[0, b], [c, 0]], exact=True)
    return float(res.pvalue), b, c


def evaluate(log_dir: str):
    current = sample_results(log_dir)
    rates = {k: (sum(v.values()) / len(v) if v else 0.0) for k, v in current.items()}
    baseline = json.loads(BASELINE.read_text()) if BASELINE.exists() else {}

    failures = []
    warnings = []
    for key, rate in rates.items():
        # The hard floor is a threshold on purpose: "this arm is broken" needs no
        # significance test. Statistics are for detecting CHANGE, not brokenness.
        if rate < HARD_FLOOR:
            failures.append(f"❌ HARD: {key} at {rate:.1%} < floor {HARD_FLOOR:.0%}")

        base_entry = baseline.get(key)
        if base_entry is None:
            warnings.append(f"⚠️ NEW: {key} at {rate:.1%} (no baseline)")
            continue

        base_samples = base_entry["samples"]
        base_rate = sum(base_samples.values()) / len(base_samples)
        delta = rate - base_rate
        p, regressed, improved = paired_test(base_samples, current[key])

        # BOTH conditions must hold to fail: the drop is big enough to care about,
        # AND the paired test says it is unlikely to be noise. Either alone is a
        # false-alarm generator — and a gate that cries wolf gets switched off.
        if delta <= FAIL_DELTA and p < ALPHA:
            failures.append(
                f"❌ REGRESSION: {key} {base_rate:.1%}→{rate:.1%} ({delta:+.1%}) "
                f"— {regressed} case(s) broke, {improved} fixed, McNemar p={p:.4f}"
            )
        elif delta <= FAIL_DELTA:
            warnings.append(
                f"⚠️ LARGE BUT NOT SIGNIFICANT: {key} {delta:+.1%}, McNemar p={p:.3f} "
                f"(only {regressed + improved} case(s) changed — underpowered, "
                f"not evidence of safety)"
            )
        elif delta <= WARN_DELTA:
            warnings.append(f"⚠️ DRIFT: {key} {base_rate:.1%}→{rate:.1%} ({delta:+.1%}, p={p:.3f})")

    print("## Gate Result\n")
    if failures:
        print("**FAIL**")
        for f in failures: print(f)
    else:
        print("**PASS**")
    if warnings:
        print("\n### Warnings")
        for w in warnings: print(w)
    print("\n### Current Pass Rates")
    for k, v in sorted(rates.items()):
        print(f"- `{k}`: {v:.1%}")

    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(evaluate(sys.argv[1]))
```

**What this gate can and cannot do — read before you trust it.**

The paired test buys you real protection against flaky failures: a 12pp drop where only
one case actually flipped now warns instead of blocking the team's merge. That is the
difference between a gate people keep and a gate people delete.

But be honest about the other direction. At smoke-test N, **"not significant" is not
"safe"** — it usually means *underpowered*. With 24 paired cases you can only detect
fairly large regressions; a real 5pp harm will sail straight through this gate, and the
`LARGE BUT NOT SIGNIFICANT` warning exists to say exactly that out loud rather than let
a green check imply an all-clear. That is why the three-tier design has a nightly full
run behind the PR smoke run, and why Module 7's flakiness floor matters: **never set
`FAIL_DELTA` tighter than your measured noise floor.**

If you want the number instead of the vibe — how big a regression *can* this gate see at
your N? — that is the minimum detectable effect, and Phase 2 Module 5 makes you compute
it. Put it in your README next to the gate config. A threshold whose detectable minimum
nobody has computed is a threshold somebody made up.

How to seed the baseline:

```bash
cd phase-3
inspect eval sql_eval/task.py --model openai/gpt-4o-mini --log-dir logs/baseline
python -c "
from sql_eval.gate import sample_results
import json
# Store PER-CASE outcomes, not just the rate — the paired test needs them.
snap = {k: {'samples': v} for k, v in sample_results('logs/baseline').items()}
json.dump(snap, open('sql_eval/baseline_snapshot.json','w'), indent=2)
"
```

### 🎥 DEMO — wire the gate into CI

Add to your workflow:

```yaml
      - name: Run gate
        working-directory: phase-3
        run: python -m sql_eval.gate logs/ci
```

If `gate.py` exits 1, the workflow fails — blocking merge.

### 🧪 LAB 7.1 — Simulate a regression and verify the gate catches it

1. Deliberately break your treatment prompt (e.g., remove the
   instruction telling the model to output SQL in a code block).
2. Open a PR.
3. CI should run, detect lower treatment pass-rate, and fail the gate.
4. Verify the PR is blocked from merging.
5. Revert; verify CI passes again.

Commit screenshots of the blocked + unblocked states to
`phase-3/lab-7-1-gate-demo/`.

### 🧪 LAB 7.2 — Measure your CI's flakiness floor

Run the **same** smoke eval 5 times without changing anything. Record
pass-rates each time.

- What's the spread (max - min)?
- That's your floor for `WARN_DELTA`. Don't set warn-tolerance below it.

Commit `phase-3/lab-7-2-flakiness.md` with the numbers and your chosen
thresholds.

### 🎥 DEMO — stop guessing `FAIL_DELTA`; simulate it

"Don't set the threshold below your noise floor" is right but hand-wavy. A QA engineer
doesn't eyeball a threshold — they measure the false-alarm rate each candidate produces
and pick from the curve. Running your real eval 500 times to do that would cost a
fortune, so model the noise instead. Create `phase-3/demos/gate_sim.py`:

```python
"""Pick FAIL_DELTA by simulating the gate against its own noise, not by taste.

The gate compares this run's pass-rate to a baseline and fails if it dropped more than
FAIL_DELTA. Under NO real regression, the pass-rate still wobbles from run to run
(temperature, ties, provider jitter). A too-tight FAIL_DELTA turns that wobble into
red builds, the team loses trust, and the gate gets disabled — the worst outcome,
because now nothing is watching.

This asks the empirical question directly: for each candidate FAIL_DELTA, if there is
NO real regression, how often does the gate cry wolf?
"""
import random

random.seed(0)

N_CASES = 24            # your smoke-suite size
TRUE_PASS_RATE = 0.75   # measured on your baseline
N_TRIALS = 5000         # simulated CI runs per candidate threshold


def one_run_pass_rate(n: int, p: float) -> float:
    """One eval run: n independent cases each passing with prob p. No real change."""
    return sum(random.random() < p for _ in range(n)) / n


def false_alarm_rate(fail_delta: float) -> float:
    """Fraction of no-regression runs the gate would WRONGLY fail."""
    baseline = TRUE_PASS_RATE
    fires = 0
    for _ in range(N_TRIALS):
        rate = one_run_pass_rate(N_CASES, TRUE_PASS_RATE)
        if rate - baseline <= fail_delta:   # same rule as gate.py
            fires += 1
    return fires / N_TRIALS


if __name__ == "__main__":
    for n in (N_CASES, 100):
        print(f"\nN={n} cases, base rate {TRUE_PASS_RATE:.0%}, {N_TRIALS} simulated runs")
        print(f"{'FAIL_DELTA':>12}  {'false-alarm rate':>16}")
        for fd in (-0.02, -0.04, -0.06, -0.08, -0.10, -0.15):
            fires = sum(one_run_pass_rate(n, TRUE_PASS_RATE) - TRUE_PASS_RATE <= fd
                        for _ in range(N_TRIALS)) / N_TRIALS
            flag = "  <- too noisy" if fires > 0.05 else "  ok"
            print(f"{fd:>12.0%}  {fires:>15.1%}{flag}")
```

Run it, and read the N=24 block first. ✅ **You should see something uncomfortable:**
*every* candidate threshold is noisy. Even `FAIL_DELTA = -15%` still cries wolf ~5% of
the time — a full 15-point drop demanded before the gate fires, and it *still* misfires
one build in twenty. There is no good threshold at N=24. The knob does not have the
setting you want.

That's the lesson, and it's the opposite of the reassuring one. A threshold loose enough
to silence the noise at N=24 is, by the same token, blind to any real regression smaller
than itself — you cannot tune your way out, because false-alarm rate and miss rate trade
directly against each other at fixed N. Now read the N=100 block: the same thresholds are
dramatically quieter. **More cases is the fix the threshold can't be.** (The other fix is
Module 5's paired `gate.py`, which asks "did specific cases flip?" instead of "did the
aggregate wobble?" — a categorically more powerful question at the same N.)

Simulation earns its keep precisely here: it doesn't hand you a comfortable number, it
proves when no number exists and the *design* has to change. That conclusion — "our smoke
suite is too small to gate on aggregate pass-rate; we need N≥100 or a paired test" — is
exactly the kind of finding a staff engineer is paid to reach before shipping the gate,
not after the team has learned to ignore it.

### 🧪 LAB 7.2b — Draw your own gate's operating curve

Adapt `gate_sim.py` to your suite: set `N_CASES` and `TRUE_PASS_RATE` to your real
measured values, run it, and additionally simulate a *real* 5pp regression (drop
`TRUE_PASS_RATE` by 0.05 for the "current" run) to get the **miss rate** — how often the
gate lets a genuine 5pp drop through.

Commit `phase-3/lab-7-2b-gate-curve.md` with: a table of false-alarm rate vs miss rate
across FAIL_DELTA values, the threshold you chose, and one sentence naming the smallest
regression your gate can actually catch at your N. If that number is bigger than a
regression you'd care about, say so — and say what you'd change (more cases, or the
paired test).

### 🐛 Common mistakes in Module 7

| Mistake | What goes wrong |
|---|---|
| Setting `FAIL_DELTA = -0.01` | Build fails on intrinsic noise; team disables gate |
| No baseline snapshot | Every new eval is "new" and ungated |
| Updating baseline on every run | Hides slow regressions over weeks |
| Hard floor too high | Blocks PRs on first deploy of a hard task |
| Gate runs only the regression check, not the value of the run | Build fails silently with no PR comment explaining what happened |

### ❓ Quiz

1. Why is hard-fail-only the right policy for PR smoke runs with N=5?
2. What's the difference between WARN and FAIL deltas?
3. Where does your "flakiness floor" come from, and how do you measure it?
4. When should you update `baseline_snapshot.json`?
5. The gate fails because a brand new task is added. How should the workflow handle it?

✅ **Checkpoint:** labs 7.1 + 7.2 done; gate proven to catch a real regression. Move to Module 8.

---

## Module 8 — Snapshot Testing & Dataset Versioning (~3 h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

Three things in your eval can change between runs:
1. The model (provider update)
2. The eval framework / scorer code
3. The dataset

If you don't version each one, you can't answer the question every PM
will eventually ask: **"Did our model get worse, or did our test get
harder?"**

### 🧠 The 60-second answer — three pinning techniques

| What | How to pin |
|---|---|
| **Model** | Use full snapshot ID: `openai/gpt-4o-mini-2024-07-18`, not bare `gpt-4o-mini` |
| **Framework** | Pin in `requirements.txt`: `inspect-ai==0.3.45` |
| **Dataset** | Git tag dataset versions; checksum cases.yaml; embed hash in run metadata |

For *output drift detection*, layer in **snapshot testing**: store the
model's output verbatim for a frozen "canary set" and diff future runs
against it.

### 🧠 Deep dive — snapshot testing for LLMs

Borrowed from frontend testing (Jest snapshots). Workflow:

1. Pick a small canary set (~5 stable cases).
2. Run them once, save raw model outputs as the "golden" snapshot.
3. On every future run, compare current outputs to the golden via:
   - Exact match (rare, only for highly-constrained prompts)
   - Embedding similarity (cheap, robust)
   - LLM-judge "semantically equivalent?" (gold standard, expensive)
4. Flag any case where similarity drops below a threshold.

This catches **silent behavior drift** that pass/fail metrics miss
(e.g., "model still passes, but answers are now twice as long").

### 🎥 DEMO — snapshot scorer

```python
# phase-3/sql_eval/snapshot_scorer.py
import json
from pathlib import Path

# NOANSWER is Inspect's "this scorer has no opinion" value, alongside CORRECT /
# INCORRECT / PARTIAL. Inspect's scorer API has churned across 0.3.x — if this import
# fails, check your version's value constants and adjust. The *idea* is what matters
# and it ports to any framework: you need a third verdict that is neither pass nor
# fail, or "unchecked" gets silently counted as "fine".
from inspect_ai.scorer import NOANSWER, Score, scorer, accuracy
from openai import OpenAI

GOLDEN = Path(__file__).parent / "golden_snapshots.json"
SIMILARITY_THRESHOLD = 0.85

# Pinned, and written into every golden record. See the scorer below for why:
# a stored vector is only comparable to a fresh one from the SAME embedder.
EMBEDDING_MODEL = "text-embedding-3-small"

client = OpenAI()

def embed(text: str) -> list[float]:
    r = client.embeddings.create(model=EMBEDDING_MODEL, input=text)
    return r.data[0].embedding

def cosine(a, b):
    import math
    dot = sum(x*y for x,y in zip(a,b))
    na = math.sqrt(sum(x*x for x in a))
    nb = math.sqrt(sum(x*x for x in b))
    return dot / (na * nb)

@scorer(metrics=[accuracy()])
def snapshot_match():
    golden = json.loads(GOLDEN.read_text()) if GOLDEN.exists() else {}
    async def score(state, target):
        case_id = state.sample_id
        actual = state.output.completion

        if case_id not in golden:
            # NOANSWER, not pass. A case with no golden has not been *checked* — and
            # "unchecked" must never score the same as "verified correct".
            #
            # Returning 1.0 here is the single most seductive bug in snapshot testing:
            # you add a canary, CI goes green, and you believe it is guarding you. It
            # guards nothing, forever, and it is silent about it. The scorer is not
            # asserting the output is right — it is admitting it has no idea.
            return Score(value=NOANSWER, answer=actual,
                         explanation=f"NO GOLDEN for {case_id} — bless it with "
                                     f"`python -m sql_eval.bless {case_id}` before trusting this")

        g = golden[case_id]
        # Pin the embedding model alongside the vector. Embedding models get silently
        # upgraded; when that happens the old vectors are not comparable to new ones,
        # and every similarity quietly drifts. A snapshot whose embedder you cannot
        # name is a snapshot of nothing.
        if g.get("embedding_model") != EMBEDDING_MODEL:
            return Score(value=NOANSWER, answer=actual,
                         explanation=f"golden was embedded with {g.get('embedding_model')!r}, "
                                     f"now running {EMBEDDING_MODEL!r} — re-bless, do not compare")

        sim = cosine(g["embedding"], embed(actual))
        ok = sim >= SIMILARITY_THRESHOLD
        return Score(value=1.0 if ok else 0.0, answer=actual,
                     explanation=f"sim={sim:.3f} (threshold {SIMILARITY_THRESHOLD}, "
                                 f"embedder {EMBEDDING_MODEL})")
    return score
```

Two things there are worth stealing for any snapshot system you build.

**Unchecked is not a pass.** The original version of this scorer returned `1.0` when a
case had no golden. That is how you end up with a canary set that is permanently green
and permanently useless — nobody blesses it, and CI cheerfully agrees every time.
`NOANSWER` is the honest verdict: this scorer has no opinion, and your gate must decide
what to do with that (Module 7 — treat it as a warn, never as a pass).

**Record the embedder next to the embedding.** Providers upgrade embedding models
without asking you. When they do, your stored vectors and your fresh vectors live in
different spaces, every cosine drifts a little, and you will spend a day blaming your
prompt. Pin `EMBEDDING_MODEL`, store it in the golden file, and refuse to compare
across a change.

To **accept** new snapshots (deliberate update), run a script that loads
fresh outputs, embeds them, writes them to `golden_snapshots.json` — and
commit the JSON. Snapshot reviews now happen in code review.

### 🎥 DEMO — dataset versioning, minimal

Three approaches, in order of complexity:

1. **Git + hash** (simplest, recommended for this bootcamp):
   ```python
   # In your dataset.py
   import hashlib
   def dataset_hash() -> str:
       content = (ROOT / "cases.yaml").read_bytes() + (ROOT / "schema.sql").read_bytes()
       return hashlib.sha256(content).hexdigest()[:12]
   ```
   Embed in Inspect AI metadata (`Task(metadata={"dataset_hash": dataset_hash()})`)
   and surface in PR comment.

2. **Git tags** for the dataset folder:
   ```bash
   git tag dataset-v1.2 phase-2/dataset/
   ```
   Reference by tag in workflow.

3. **DVC** (data version control): proper Git-LFS-style versioning. Overkill
   unless your dataset > 100MB. Look at https://dvc.org/ when you need it.

### 🧪 LAB 8.1 — Pin everything

Update:
- `phase-3/requirements.txt`: pin `inspect-ai`, `openai`, `anthropic` to specific versions
- `phase-3/sql_eval/task.py`: use full model snapshot IDs
- `phase-3/sql_eval/dataset.py`: compute + log `dataset_hash`
- Add `dataset_hash`, `inspect_ai version`, model snapshot to your PR comment

Commit. Open a PR. Verify the comment shows all four pins.

### 🧪 LAB 8.2 — Build a canary snapshot set

1. Pick 5 cases from your dataset that are stable / well-defined.
2. Run them once on `gpt-4o-mini` with the treatment arm.
3. Embed outputs, save `golden_snapshots.json`.
4. Add a CI job that runs the snapshot scorer on the canary set on every PR.
5. Make a trivial code change. PR should pass snapshot check.
6. Make a change that intentionally alters output style (e.g., add "Output
   as numbered list" to system prompt). PR should fail snapshot check.

Commit `phase-3/lab-8-2-snapshots/`.

### 🐛 Common mistakes in Module 8

| Mistake | Symptom | Fix |
|---|---|---|
| Bare model names | Run last month and run today silently diverge | Always use snapshot ID |
| Unpinned framework | Inspect AI upgrade changes default scorer behavior | Pin in requirements |
| Snapshot diffs reviewed in stdout instead of git | Easy to rubber-stamp | Commit `golden_snapshots.json`; review in PRs |
| Threshold too tight | Every minor stylistic shift fails the build | Tune similarity threshold; consider judge-based snapshot |
| No dataset hash | "Did the dataset change?" requires git archaeology | Compute + log on every run |

### ❓ Quiz

1. Name three things that can drift between eval runs.
2. Why is "snapshot testing for LLMs" different from snapshot testing in frontend?
3. What goes in `golden_snapshots.json`, and where do you store it?
4. Embedding-similarity vs LLM-judge for snapshot diff — when each?
5. How do you handle a deliberate snapshot update (not a regression)?

✅ **Checkpoint:** labs 8.1 + 8.2 done; pins logged; snapshot check works. Move to Module 9.

---

## Module 9 — Cost Guardrails & Observability (~2 h)

> 🎥 *Video module — recommended length: 14 min*

### 🪝 The hook

Friday: you push a small refactor to your CI workflow. Saturday: you wake
up to a $312 OpenAI bill. The refactor introduced an infinite retry on a
flaky case. You're now googling "how to expense $312 mistake."

This module exists so that doesn't happen.

### 🧠 The 60-second answer — five guardrails to install today

1. **Provider-level hard cap** (OpenAI: Settings → Limits → Monthly budget). Set this *first*.
2. **Per-workflow cost budget** — compute cost from tokens, abort run if it crosses a threshold.
3. **`timeout-minutes`** on every CI job.
4. **`max_tokens`** on every call.
5. **Concurrency cap** in Inspect AI: `--max-connections 5`.

Pair with **observability**:
- Push every CI run's (timestamp, dataset hash, framework versions, model,
  arm, pass-rate, tokens, cost) to a SQLite DB committed to the repo.
- Render a simple HTML dashboard (`pandas` + `matplotlib` are fine).

### 🧠 Deep dive — per-workflow cost cap

Add a budget step in your CI:

```python
# phase-3/sql_eval/cost_gate.py
import sys
from pathlib import Path
from inspect_ai.log import read_eval_log

BUDGET_USD = 5.00  # per workflow run

def total_cost(log_dir: str) -> float:
    total = 0.0
    for p in Path(log_dir).glob("*.eval"):
        log = read_eval_log(str(p))
        # Inspect AI tracks usage in log.stats / log.results
        for s in log.samples:
            if s.model_usage:
                # adjust based on your installed Inspect AI version's API
                total += s.model_usage.get("total_cost", 0.0) or 0.0
    return total

if __name__ == "__main__":
    cost = total_cost(sys.argv[1])
    print(f"Run cost: ${cost:.4f} (budget ${BUDGET_USD})")
    sys.exit(1 if cost > BUDGET_USD else 0)
```

Add to workflow:

```yaml
      - name: Cost gate
        working-directory: phase-3
        run: python -m sql_eval.cost_gate logs/ci
```

### 🧠 Deep dive — historical results in SQLite

```python
# phase-3/sql_eval/persist.py
import sqlite3
from pathlib import Path
from inspect_ai.log import read_eval_log
from datetime import datetime

DB = Path(__file__).parent.parent / "results.db"

def init():
    c = sqlite3.connect(DB)
    c.executescript("""
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT, task TEXT, model TEXT, arm TEXT,
            n INTEGER, pass_count INTEGER, pass_rate REAL,
            cost_usd REAL, tokens_in INTEGER, tokens_out INTEGER,
            latency_p50 REAL, latency_p95 REAL,
            dataset_hash TEXT, inspect_version TEXT, commit_sha TEXT
        );
    """)
    return c

def store(log_dir: str, dataset_hash: str, inspect_ver: str, commit: str):
    c = init()
    for p in Path(log_dir).glob("*.eval"):
        log = read_eval_log(str(p))
        n = len(log.samples)
        passes = sum(1 for s in log.samples if s.scores and
                     any(sc.value == 1.0 for sc in s.scores.values()))
        c.execute("""INSERT INTO runs(timestamp,task,model,arm,n,pass_count,pass_rate,
                                       dataset_hash,inspect_version,commit_sha)
                     VALUES (?,?,?,?,?,?,?,?,?,?)""",
                  (datetime.utcnow().isoformat(), log.eval.task, log.eval.model,
                   log.eval.task.split("_")[-1] if "_" in log.eval.task else "n/a",
                   n, passes, passes/n if n else 0,
                   dataset_hash, inspect_ver, commit))
    c.commit()
```

Wire into nightly workflow:

```yaml
      - name: Persist results
        if: github.event_name == 'schedule' || github.ref == 'refs/heads/main'
        working-directory: phase-3
        run: python -m sql_eval.persist logs/ci "$DATASET_HASH" "$INSPECT_VERSION" "${{ github.sha }}"

      - name: Commit results DB
        run: |
          git config user.name "ai-evals-bot"
          git config user.email "bot@example.com"
          git add phase-3/results.db
          git commit -m "ci: nightly eval results" || echo "no changes"
          git push
```

### 🎥 DEMO — render a "pass-rate over time" chart

```python
# phase-3/sql_eval/chart.py
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DB = Path(__file__).parent.parent / "results.db"
c = sqlite3.connect(DB)
df = pd.read_sql("SELECT * FROM runs ORDER BY timestamp", c)

fig, ax = plt.subplots(figsize=(10,5))
for (task, model), g in df.groupby(["task","model"]):
    ax.plot(pd.to_datetime(g["timestamp"]), g["pass_rate"], marker="o",
            label=f"{task}@{model}")
ax.set_ylim(0,1); ax.set_ylabel("Pass rate"); ax.legend(loc="lower right")
ax.grid(alpha=0.3); ax.set_title("Eval pass-rate over time")
plt.tight_layout()
plt.savefig("phase-3/sql_eval/pass_rate.png", dpi=120)
print("Saved phase-3/sql_eval/pass_rate.png")
```

Run after a few nightly runs accumulate. Embed the PNG in your README.

### 🧪 LAB 9.1 — Set up provider-level + workflow-level caps

1. OpenAI dashboard → set monthly hard cap to a number you'd be okay
   losing if it leaks.
2. Anthropic console → same.
3. Add `cost_gate.py` to your CI workflow.
4. Test it: deliberately set `BUDGET_USD = 0.01` and verify the gate fails.

Commit `phase-3/lab-9-1-cost-caps.md` with screenshots.

### 🧪 LAB 9.2 — Nightly results in SQLite + chart

1. Add a `schedule:` trigger to your workflow:
   ```yaml
   on:
     schedule:
       - cron: "0 6 * * *"  # 6am UTC daily
   ```
2. Run it manually 2-3 times via `workflow_dispatch`.
3. Verify `results.db` accumulates rows.
4. Generate `pass_rate.png`. Commit it.

Commit `phase-3/lab-9-2-history/`.

### 🐛 Common mistakes in Module 9

| Mistake | What goes wrong |
|---|---|
| Soft caps only | "I'll watch it" doesn't survive a Saturday |
| No `max_tokens` | One runaway generation = $5 cost |
| No `timeout-minutes` | One stuck call = 6 hours of Actions billing |
| Storing DB as artifact | Lost across runs; can't trend |
| Pushing DB on every PR | Merge conflicts on `results.db`; restrict commits to `main`/cron |
| Concurrency cap too low | CI runs take an hour; eng team disables eval |
| Concurrency cap too high | Provider rate-limits; spurious failures |

### ❓ Quiz

1. What are the five guardrails to install today?
2. Why is a workflow-level cost gate not enough on its own?
3. Where should historical results live, and why not as Actions artifacts?
4. What's the right concurrency for Inspect AI in CI (rough)?
5. Your nightly run failed because the cost gate tripped at $5.02 (budget $5). What's the right fix — raise budget, fix run, or both?

✅ **Checkpoint:** labs 9.1 + 9.2 done; results.db has ≥3 rows; pass_rate.png checked in. Move to capstone.

---

## Module 10 — Evaluating RAG Systems — The Triad & Retrieval Metrics (~3h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

A PM files the bug: *"The assistant said our refund window is 14 days. It's 30."* You re-run it. Sometimes it says 14, sometimes 30, sometimes "I don't have that information." Three different failures, one symptom: **"the answer is wrong."**

In Selenium days, "wrong text on the page" had one suspect: the front end. In a RAG system there are two, and they look identical from the outside. Either the retriever handed the model the *14-day legacy policy chunk* (a **retrieval** bug), or it handed over the correct *30-day chunk* and the model ignored it / hallucinated over it (a **generation** bug). You cannot fix what you cannot localize, and a single pass/fail assertion localizes nothing. This module gives you the instrument panel that splits one red light into two.

### 🧠 The 60-second answer

RAG = **Retrieve** relevant chunks, then **Generate** an answer conditioned on them. Two stages → two failure modes → you need metrics that isolate each stage. The **RAG triad** does exactly that:

```
            QUESTION
               │
   ┌───────────▼────────────┐
   │  RETRIEVER (vector DB) │
   └───────────┬────────────┘
        retrieved context
               │
   ┌───────────▼────────────┐
   │   GENERATOR (the LLM)  │
   └───────────┬────────────┘
            ANSWER

  Triad edge          Question it answers              Localizes
  ───────────────────────────────────────────────────────────────
  Context Relevance   Q ↔ Context: did we fetch the     RETRIEVAL
   (a.k.a. context     right stuff?
   precision/recall)
  Groundedness        Context ↔ Answer: is the answer    GENERATION
   (faithfulness)      supported by what we fetched?
  Answer Relevance     Q ↔ Answer: does the answer        GENERATION
   (response rel.)      actually address the question?
```

Read it as a **truth table**, not three separate gauges:

| Context Rel. | Groundedness | Answer Rel. | Verdict |
|---|---|---|---|
| low | — | — | **Retrieval bug** — wrong/missing chunks. Fix the retriever first; the rest is noise. |
| high | low | — | **Generation bug** — model hallucinated despite good context. |
| high | high | low | **Prompt/over-answering bug** — grounded but off-topic or rambling. |
| high | high | high | Healthy. |

Groundedness and answer relevance are **reference-free** (no gold answer needed — only the question, context, and answer), which is why they scale to production logs. That same property is their trap (see the validation caveat below).

### 💡 Why this matters (for a QA / harness engineer)

| Your old instinct | The RAG translation |
|---|---|
| "Locator found the wrong element vs. element rendered wrong." | Retrieval failure vs. generation failure — same triage discipline, new layer. |
| `assert text == expected` | A single end-to-end assertion is a smoke test. The triad is your *failure localizer* — it tells you which subsystem to hand the bug to. |
| Flaky test → quarantine and bisect | Flaky answer → compute the triad over N runs; the metric that's low *and* variable is your culprit stage. |
| Page Object isolates UI from logic | Evaluate the **retriever in isolation** with IR metrics (precision@k, recall, MRR, nDCG) before you ever blame the LLM. |

**For the capstone** (measuring the terse-output instruction "caveman" on Copilot CLI): if you bolt a docs-retrieval step on so the agent can answer "how do I use flag X," you've built a RAG system, and "the agent gave a wrong CLI answer" now has **three** possible culprits, not one. Did retrieval never fetch the chunk containing flag X (context recall)? Did it fetch it and the model still fumbled (generation)? Or did the model get it right and **caveman's terseness truncate the flag out of the final answer** — correct reasoning, lossy delivery?

That third one is the whole reason caveman is worth studying, and it's invisible without the triad. Note where it sits: caveman is an instruction *inside* the context, so it cannot drop a retrieved chunk — retrieval already happened. It can only compress what the agent says about it. Faithfulness stays high (nothing was hallucinated), context recall stays high (the chunk was there), and the answer is still wrong because the useful part got squeezed out on the way to the user. A pass-rate delta alone tells you none of that; it just says "worse", and you go blame the retriever.

### 🧠 Deep dive — the retriever is just a search engine, and you already test those

Strip the LLM away and the retriever is a ranked-list problem — the exact thing IR engineers have measured for 50 years. You half-know these from any search-relevance work:

- **Precision@k** — of the top *k* retrieved chunks, what fraction are relevant? Punishes junk in the context window. (Phoenix's cookbook reports ~0.80 Precision@2 on its demo.)
- **Recall** — of *all* the chunks that should have been retrieved, what fraction did we get? Punishes *missing* evidence. The silent killer: low recall hides behind high faithfulness because a model with no evidence often refuses rather than lies.
- **MRR (Mean Reciprocal Rank)** — 1/(rank of the first relevant chunk), averaged over queries. Rewards getting *a* right answer high. Great when one chunk suffices.
- **nDCG@k** — graded relevance, discounted by position. The reranker's report card; rewards putting the *most* relevant chunk at rank 1, not just somewhere in the top-k. (Phoenix demo: nDCG@2 ≈ 0.91.)

Why compute these yourself instead of only trusting an LLM judge? Because they need **no LLM and no money** — given a labeled set of (query → relevant chunk IDs), precision@k is pure set arithmetic. Deterministic, instant, free, and not subject to judge drift. Build this layer first; it's your regression tripwire on the retriever.

### 🧠 Deep dive — the caveat that keeps you employed: validate the judge before it gates

Reference-free triad metrics (faithfulness, answer relevance) are themselves **LLM judgments**. A judge that scores 0.92 faithfulness means nothing until you've shown that score *correlates with human ratings on your data*. This is the lesson from Module 8 (LLM-as-judge), applied to RAG. The RAGChecker paper (arXiv **2408.08067**) exists precisely because off-the-shelf RAG metrics disagreed with humans; its contribution is a metric suite **validated for stronger human correlation** across 8 RAG systems.

Practical rule for the harness: **never let an unvalidated LLM-judged metric gate a regression.** First label 50–100 examples by hand, compute the judge-vs-human agreement (Cohen's κ or Spearman ρ), and only promote the metric to a CI gate once agreement clears a bar you'd defend (e.g. κ ≥ 0.6). Until then it's a *dashboard signal*, not a *merge blocker*. A judge you didn't validate is a flaky test you chose to trust.

### 🎥 DEMO — instrument a tiny RAG pipeline and compute triad + precision@k

We'll build a deliberately small, dependency-light RAG over three policy snippets, then score it. No vector DB needed — an in-memory keyword/embedding retriever keeps the focus on *measurement*, not infrastructure.

**1. The pipeline** (`rag_demo.py`):

```python
# pip install sentence-transformers numpy ragas deepeval datasets
import numpy as np
from sentence_transformers import SentenceTransformer

DOCS = [
    {"id": "policy_v2_refund",  "text": "As of 2024, customers may request a refund within 30 days of purchase."},
    {"id": "policy_v1_refund",  "text": "Legacy policy (pre-2024): refunds were allowed within 14 days of purchase."},
    {"id": "shipping",          "text": "Standard shipping takes 3 to 5 business days within the EU."},
]
embedder = SentenceTransformer("all-MiniLM-L6-v2")
DOC_EMB = embedder.encode([d["text"] for d in DOCS], normalize_embeddings=True)

def retrieve(query, k=2):
    q = embedder.encode([query], normalize_embeddings=True)[0]
    scores = DOC_EMB @ q                      # cosine, since normalized
    order = np.argsort(scores)[::-1][:k]
    return [DOCS[i] for i in order]

def generate(query, contexts):
    # Stand-in for an LLM call. Real version: send query + contexts to your model.
    ctx = " ".join(c["text"] for c in contexts)
    return f"Based on the policy: {ctx.split('.')[0]}."

def rag(query, k=2):
    ctx = retrieve(query, k)
    return generate(query, ctx), ctx
```

**2. Retrieval metric — precision@k, computed by hand** (deterministic, free):

```python
def precision_at_k(retrieved_ids, relevant_ids, k):
    topk = retrieved_ids[:k]
    hits = sum(1 for cid in topk if cid in relevant_ids)
    return hits / k

QUERY = "How many days do I have to get a refund?"
GOLD_CHUNKS = {"policy_v2_refund"}            # the only correct evidence

answer, ctx = rag(QUERY, k=2)
retrieved_ids = [c["id"] for c in ctx]
print("Retrieved:", retrieved_ids)
print("Precision@2:", precision_at_k(retrieved_ids, GOLD_CHUNKS, k=2))
```

**3. The triad with Ragas** (reference-free faithfulness + answer relevance, plus reference-based context metrics). Ragas ≥ 0.2 uses `SingleTurnSample`/`EvaluationDataset`; field names are `user_input`, `response`, `retrieved_contexts`, `reference` *(verify for your version — older 0.1.x used `question`/`answer`/`contexts`/`ground_truth`)*:

```python
from ragas import evaluate, EvaluationDataset
from ragas.metrics import (
    Faithfulness, ResponseRelevancy,          # generation (reference-free)
    LLMContextPrecisionWithReference,         # retrieval
    LLMContextRecall,                         # retrieval
)

sample = {
    "user_input": QUERY,
    "response": answer,
    "retrieved_contexts": [c["text"] for c in ctx],
    "reference": "Refunds may be requested within 30 days of purchase.",
}
dataset = EvaluationDataset.from_list([sample])

result = evaluate(
    dataset,
    metrics=[Faithfulness(), ResponseRelevancy(),
             LLMContextPrecisionWithReference(), LLMContextRecall()],
    # llm=... , embeddings=...  -> wrap your judge model; defaults to OpenAI
)
print(result)   # -> {'faithfulness': .., 'answer_relevancy': .., 'context_precision': .., 'context_recall': ..}
```

**4. Same triad with DeepEval** (the "RAG triad" recipe — `AnswerRelevancyMetric` + `FaithfulnessMetric` + `ContextualRelevancyMetric`, no gold answer required):

```python
from deepeval import evaluate
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    AnswerRelevancyMetric, FaithfulnessMetric, ContextualRelevancyMetric,
)

tc = LLMTestCase(
    input=QUERY,
    actual_output=answer,
    retrieval_context=[c["text"] for c in ctx],
)
evaluate(
    test_cases=[tc],
    metrics=[AnswerRelevancyMetric(threshold=0.7, model="gpt-4o-mini"),
             FaithfulnessMetric(threshold=0.7, model="gpt-4o-mini"),
             ContextualRelevancyMetric(threshold=0.7, model="gpt-4o-mini")],
)
```

DeepEval maps each metric to a knob to turn: **answer relevancy → your prompt**, **faithfulness → the generator model**, **contextual relevancy → chunk size / top-k / embedding model**. That mapping *is* the localizer.

### 🧪 LAB 10.1 — Break it twice; let the triad name the culprit (50 min)

Goal: prove the triad localizes failures to the right stage by injecting one retrieval bug and one generation bug, and reading the metric signature of each.

1. **Baseline.** Run the DEMO pipeline on three queries (refund, shipping, plus one out-of-scope question). Record the full triad + precision@2 in a table. This is your green row.
2. **Break #1 — retrieval.** Force the retriever to return the *wrong* chunk: hard-code `retrieve()` to return `policy_v1_refund` (the 14-day legacy policy) for the refund query, or set `k=1` and corrupt the ranking. Re-score.
   - **Expected signature:** context precision/recall **drops**, faithfulness may stay *high* (the model is faithfully repeating the wrong chunk!). This is the classic trap — a confidently-grounded wrong answer.
3. **Break #2 — generation (over-answering).** Restore correct retrieval. Now swap `generate()`'s prompt for an over-eager one: *"Answer the question AND add three related tips the customer might find useful."* Re-score.
   - **Expected signature:** context metrics stay high, faithfulness drops (the "tips" aren't in context) and/or **answer relevance drops** (padding dilutes the actual answer).
4. **Write the localization table** — one row per scenario, columns `[context_prec, context_recall, faithfulness, answer_rel] → diagnosis`. One sentence each: which stage, why, what you'd hand the dev.
5. **Commit** `rag_demo.py`, `lab10_localization.py`, and `lab10_results.md` (the table) to your bootcamp repo under `phase-3/module10/`.

Deliverable: the results table must show **two distinct metric signatures** that point to two different stages from the same "wrong answer" symptom.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Reading the triad metrics one at a time | You "fix" the LLM but the bug was retrieval; nothing improves | Read all three as a truth table — low context relevance vetoes everything downstream |
| Trusting faithfulness alone | Confident, grounded, **wrong** answers slip through | High faithfulness on a *wrong* chunk is still wrong — pair it with context recall/precision |
| Gating CI on an unvalidated LLM judge | Mysterious regressions/passes; judge drifts between model versions | Validate judge-vs-human agreement (κ/ρ) on 50–100 labels before it can block a merge (RAGChecker, 2408.08067) |
| Only measuring the end-to-end answer | "Wrong answer" tickets you can't triage | Evaluate the retriever in isolation first with precision@k / recall / nDCG (no LLM, free, deterministic) |
| Confusing precision and recall | Adding more chunks "fixes" recall but tanks precision and floods the context | Precision = no junk; recall = nothing missing. They trade off — pick the target per use case |
| Pinning `k` and forgetting it | nDCG looks fine at k=5 but the answer uses only rank-1 | Report metrics @ the *k you actually feed the model*, and sweep k as a hyperparameter |

### ❓ Quiz

1. An answer is wrong. Context relevance is **low**, faithfulness is **high**. Which stage is broken and why? *(Retrieval — the model faithfully reproduced the wrong/irrelevant chunk it was given. Fix the retriever; the generator is behaving.)*
2. Which two triad metrics are **reference-free**, and why does that matter for production? *(Faithfulness/groundedness and answer relevance — they need only question+context+answer, not a gold label, so they run on live logs at scale.)*
3. You retrieve 5 chunks; chunks at ranks 1 and 4 are relevant. What is precision@5, and roughly where does MRR land? *(Precision@5 = 2/5 = 0.40; MRR = 1/1 = 1.0 since the first relevant chunk is at rank 1.)*
4. Why must you validate an LLM-judged RAG metric before it gates a regression? *(The judge is itself a fallible model; without measured human correlation a high score is meaningless and the gate becomes a flaky test you chose to trust. See RAGChecker, 2408.08067.)*
5. Context recall is 0.5 but faithfulness is 0.95. How can both be true, and what's the risk? *(Half the needed evidence is missing, but the model only answered from what it had — so it's "faithful" to an incomplete context and likely gives an incomplete or hedged answer. Faithfulness can mask a recall hole.)*

### 📚 Resources

- **Ragas docs — metrics reference** (https://docs.ragas.io) — canonical definitions and current API for faithfulness, response relevancy, context precision/recall; check the version selector, the metric classes were renamed across 0.1 → 0.2+.
- **DeepEval — RAG triad guide** (https://deepeval.com/guides/guides-rag-triad) — the reference-free triad recipe and, crucially, the metric→hyperparameter mapping that turns a low score into a fix.
- **Arize Phoenix — Evaluate RAG cookbook** (https://arize.com/docs/phoenix/cookbook/evaluation/evaluate-rag) — end-to-end traced example computing both retrieval metrics (Precision@k, nDCG, hit rate) and response metrics (correctness, faithfulness); the model for instrumenting a real pipeline.
- **RAGChecker** (arXiv 2408.08067, https://arxiv.org/abs/2408.08067) — fine-grained retrieval-vs-generation diagnostic metrics, validated for human correlation; read this for *why* the validation caveat is non-negotiable.
- **DeepLearning.AI — Building & Evaluating Advanced RAG** (https://learn.deeplearning.ai/courses/building-evaluating-advanced-rag/) — short course introducing the triad with TruLens; the gentle on-ramp before you wire it into a harness.

### ✅ Checkpoint

**Module 10 complete when:** `phase-3/module10/lab10_results.md` is committed and shows **two distinct triad signatures** from the same "wrong answer" symptom — one row where the context metrics drop (localized to retrieval) and one row where context stays high but faithfulness and/or answer relevance drop (localized to generation) — each with a one-sentence diagnosis naming the responsible stage.

---

## Module 11 — Judge Reliability & Compound Judges (~2h)

> 🎥 *Video module — recommended length: 18 min*

### 🪝 The hook

In Phase 2 you calibrated a single-prompt LLM judge against 50 human-labeled examples. It hit 78% agreement. Ship it, right?

Then you swapped the *order* of the two answers in the A/B comparison and re-ran it. Agreement dropped to 64% — the judge was quietly preferring whichever answer came **first**. You fixed that with a position swap. Then someone pointed out your judge is from the same model family as the system it's grading, and self-preference bias was inflating your "caveman" win rate by ~6 points.

A single prompt asking one model "is this good, yes/no?" is the LLM equivalent of a single `assert element.is_displayed()` with no retry, no wait, no second check. It flakes. The fix isn't a *bigger* judge — it's a **compound** judge: small models doing one job each, chained and cross-checked, measured against humans, and versioned like any other piece of test infrastructure.

### 🧠 The 60-second answer

A **compound judge** decomposes "score this" into stages, each a cheap focused call:

```
          single-prompt judge                 compound judge (judge-time compute)
        ┌──────────────────────┐         ┌───────────┐  ┌───────────┐  ┌────────────┐
input → │ "rate 1-5, explain"  │ → score │ EXPLAINER │→ │ VERIFIER  │→ │ AGGREGATOR │ → score
        │  (one big model)     │         │ reason +  │  │ check the │  │ pool N runs│
        └──────────────────────┘         │ proposed  │  │ reasoning │  │ (mean/max/ │
                                         │ score     │  │ is sound  │  │  vote)     │
                                         └───────────┘  └───────────┘  └────────────┘
```

| | Single-prompt judge | Compound judge |
|---|---|---|
| Calls per verdict | 1 | 2–N (cheap models) |
| Failure mode | one bad sample = wrong verdict | verifier catches unsupported reasoning; pooling averages out variance |
| Cost vs. one big reasoning model | — | **lower** for equal/better accuracy (Verdict's central result) |
| Tunable | prompt only | per-stage model, role, and N (test-time compute knob) |

The research result that makes this worth your time: Verdict (Haize Labs) shows composed small-model judges **match or beat o1/o3-mini-class reasoning judges at a fraction of the cost and latency**. You buy reliability with *architecture*, not with a more expensive model.

### 💡 Why this matters (for a QA / harness engineer)

| Selenium-era instinct | LLM-judge translation |
|---|---|
| Never trust one flaky assertion — add an explicit wait + a second check | Never trust one judge call — add a verifier stage |
| A test that passes/fails depending on element order is broken | A judge whose verdict flips on answer order is broken — position swap is mandatory |
| Pin your test framework version; a silent upgrade invalidates last week's results | **Version your judge** — prompt + model + pipeline are a release artifact |
| Your test suite is only as good as its agreement with "what a human would call a bug" | Your judge is only as good as its **agreement-with-human rate** — track it as a first-class metric, not a one-time calibration |

For the running capstone — measuring whether the **"caveman" token-compressor** on Copilot CLI actually preserves task success — this is the difference between a credible number and a vibe. A single-prompt judge that prefers verbose answers will systematically *punish* the compressor (it strips words!). A compound judge with a verifier stage ("does the compressed answer still contain the facts needed to complete the task?") plus a human-agreement number you can defend is what turns "the compressor feels fine" into "the compressor preserves task success at 91% ± 3, judge–human agreement κ=0.74."

### 🧠 Deep dive — agreement-with-human as a first-class metric

Raw "% agreement" lies when classes are imbalanced. If 85% of answers are "pass", a judge that *always says pass* scores 85% and looks great. Use **Cohen's κ** (kappa), which corrects for agreement-by-chance:

```python
from sklearn.metrics import cohen_kappa_score
# human_labels, judge_labels: parallel lists of "pass"/"fail"
kappa = cohen_kappa_score(human_labels, judge_labels)
# κ < 0.2 poor · 0.2–0.4 fair · 0.4–0.6 moderate · 0.6–0.8 substantial · >0.8 near-perfect
```

Rule of thumb for harness work: ship a judge at **κ ≥ 0.6** on a held-out human set, and re-measure κ every time you touch the judge. Report κ *and* raw agreement — κ for honesty, raw % for the stakeholders who don't know what κ is.

### 🧠 Deep dive — versioning your judge

A judge is code. Treat its identity as the tuple that determines its verdicts:

```yaml
# judges/caveman_judge.v3.yaml  — commit this next to the eval it powers
judge_id: caveman-task-success
version: 3
pipeline: explainer->verifier->mean_pool(n=3)
models: { explainer: gpt-4o-mini, verifier: gpt-4o-mini }
bias_controls: [position_swap, cross_family_check]
calibration: { human_set: human_labels_v2.jsonl, kappa: 0.74, raw_agreement: 0.91 }
created: 2026-06-26
```

Why: when your compressor win-rate jumps next month, the first question is "did the *system* change or did the *judge* change?" If the judge is versioned and pinned, you can answer it. If it isn't, every result is unfalsifiable.

> **Framework-currency note (as of writing, mid-2026):** OpenAI's *hosted* Evals **platform** is being deprecated — steer new work to **Datasets + graders** (their guides) and, separately, the still-maintained OSS **`openai/evals`** framework/registry on GitHub; OpenAI's own migration guidance points toward **promptfoo**. On the observability side, **Langfuse** is the self-hostable OSS observability+eval peer to **Phoenix** (Module 9/10) — if you want LLM-as-judge scoring on live production traces with annotation queues and datasets you can host yourself, it slots in next to Inspect AI/promptfoo cleanly. Pin to what you can self-host; hosted eval products are churning.

### 🎥 DEMO — wrap a single-prompt judge into a 2-stage Verdict compound judge

Goal: take the naive judge from Phase 2, rebuild it as **explainer → verifier → mean-pool**, and measure the agreement-with-human delta on the same calibration set.

```bash
pip install verdict scikit-learn        # Verdict = arXiv 2502.18018 reference impl
export OPENAI_API_KEY=sk-...
```

**Step 1 — the naive baseline (Phase 2 shape), for reference:**

```python
# naive_judge.py — single prompt, one call. This is what we're beating.
from verdict import Pipeline
from verdict.scale import DiscreteScale
from verdict.common.judge import JudgeUnit
from verdict.schema import Schema

naive = Pipeline("naive") \
    >> JudgeUnit(DiscreteScale(["pass", "fail"]), explanation=True).prompt("""
        Task: {source.task}
        Compressed answer under test: {source.answer}
        Does the answer still let a user complete the task? Reply pass or fail.
    """).via("gpt-4o-mini", retries=3, temperature=0.0)
```

**Step 2 — the compound judge (explainer → verifier → aggregator):**

```python
# compound_judge.py
from verdict import Pipeline, Layer
from verdict.scale import DiscreteScale, BooleanScale
from verdict.common.judge import JudgeUnit, CategoricalJudgeUnit
from verdict.transform import MeanPoolUnit          # pooling/aggregation
from verdict.schema import Schema

EXPLAIN = """
Task: {source.task}
Compressed answer under test: {source.answer}
Reason step by step about whether the answer preserves the facts and steps
needed to complete the task, then give a verdict: pass or fail.
"""

VERIFY = """
Task: {source.task}
Answer: {source.answer}
Proposed verdict: {previous.choice}
Reasoning: {previous.explanation}
Is the reasoning actually supported by the task and answer text above?
Reply pass to KEEP the proposed verdict, fail to OVERTURN it.
"""

# One explainer+verifier branch, repeated 3x, then mean-pooled into a stable verdict.
compound = Pipeline("compound") \
    >> Layer(
        CategoricalJudgeUnit(name="Explainer",
                             categories=DiscreteScale(["pass", "fail"]),
                             explanation=True)
            .prompt(EXPLAIN).via("gpt-4o-mini", retries=3, temperature=0.7)
        >> CategoricalJudgeUnit(name="Verifier",
                                categories=DiscreteScale(["pass", "fail"]))
            .prompt(VERIFY).via("gpt-4o-mini", retries=3, temperature=0.0),
        repeat=3
    ) \
    >> MeanPoolUnit()    # aggregate the 3 verified verdicts (map pass->1, fail->0)
```

**Step 3 — run both on the SAME human-labeled set and compute κ:**

```python
# measure.py
import json
from sklearn.metrics import cohen_kappa_score
from verdict.schema import Schema
from naive_judge import naive
from compound_judge import compound

rows = [json.loads(l) for l in open("human_labels_v2.jsonl")]  # {task, answer, human: "pass"/"fail"}

def verdicts(pipeline, key_contains, threshold=0.5):
    out = []
    for r in rows:
        sample = Schema.of(task=r["task"], answer=r["answer"])
        response, _ = pipeline.run(sample, max_workers=8)
        # naive: one choice field. compound: a pooled mean -> threshold to pass/fail.
        leaf = next(v for k, v in response.items() if key_contains in k)
        score = getattr(leaf, "score", None)
        if score is not None:                       # MeanPool returns a numeric score
            out.append("pass" if score >= threshold else "fail")
        else:                                        # naive returns a categorical choice
            out.append(leaf.choice)
    return out

human = [r["human"] for r in rows]
naive_v    = verdicts(naive,    "JudgeUnit")
compound_v = verdicts(compound, "MeanPool")

for name, v in [("naive", naive_v), ("compound", compound_v)]:
    raw = sum(a == b for a, b in zip(human, v)) / len(human)
    k   = cohen_kappa_score(human, v)
    print(f"{name:9s}  raw_agreement={raw:.2f}  kappa={k:.2f}")
```

Expected shape of the result (your exact numbers will vary by model/version):

```
naive      raw_agreement=0.78  kappa=0.55
compound   raw_agreement=0.91  kappa=0.74     <- the delta you're buying
```

The verifier kills the cases where the explainer *talks itself into* a verdict the text doesn't support; the 3× pool kills run-to-run variance. Same cheap model (`gpt-4o-mini`) throughout — the gain is architectural. *(Exact unit/import paths and `.run()` return shape can drift between Verdict releases — verify against `pip show verdict` for your version; `response` is a dict of prefix → output, `pipeline.run` returns `(response, leaf_node_prefixes)`.)*

### 🧪 LAB 11.1 — Compound judge vs. your Phase 2 naive judge (45 min)

You already have a calibrated naive judge and a human-labeled set from Phase 2. Now beat it.

1. **Reuse** your Phase 2 `human_labels.jsonl` (≥40 rows, `task`/`answer`/`human`). If it's smaller, label 10 more — you need a held-out slice you did *not* tune prompts on.
2. **Build** `compound_judge.py`: an `Explainer` (`explanation=True`, temp 0.7) → `Verifier` (temp 0.0) branch, wrapped in `Layer(..., repeat=3)` → `MeanPoolUnit()`. Keep the same cheap model your naive judge used.
3. **Add one bias control** that the naive judge lacked: either a **position swap** (if your judge is A/B comparative, run both orders and require agreement) or a **cross-family check** (swap the verifier to a *different model family*, e.g. Claude Haiku, so the judge isn't grading its own family).
4. **Measure** raw agreement *and* Cohen's κ for naive vs. compound on the identical held-out set. Record the delta.
5. **Version it.** Write `judges/caveman_judge.v1.yaml` (the schema in the deep dive) capturing pipeline, models, bias controls, and the calibration κ.
6. **Commit** `compound_judge.py`, `measure.py`, the YAML, and a 3-line `RESULTS.md` stating naive κ, compound κ, and which bias control you added.

**Deliverable in your repo:** a compound judge whose human-agreement κ is reported side-by-side with the Phase 2 naive judge, plus a versioned judge spec. Stretch: re-run the compound judge's verifier on a *second* model family and show whether κ moves (evidence your verdict isn't a single-family artifact).

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Reporting raw % agreement only | Judge looks "85% good" but always says pass | Report **Cohen's κ**; on imbalanced sets raw % is meaningless |
| Tuning prompts on the same set you measure κ on | Great numbers, falls apart in prod | Hold out a calibration slice you never tune against |
| Self-family judge (GPT grading GPT) | Compressor / self-model win-rate inflated | Cross-family verifier stage; report it in the judge version |
| Verifier just re-asks the original question | No real second opinion; κ doesn't move | Verifier must check the *reasoning against the source*, not re-grade from scratch |
| `repeat=N` with temperature=0 everywhere | Pooling adds cost, not diversity | Give the explainer temp > 0 so the N runs actually differ; keep the verifier at 0 |
| Judge changes silently between runs | Win-rate jumps, can't tell why | Pin & version the judge (prompt+model+pipeline); diff the YAML |

### ❓ Quiz

1. Your judge scores 86% raw agreement but Cohen's κ is 0.08. What's almost certainly happening? *(The set is imbalanced and the judge is collapsing to the majority class — it agrees by chance, not skill.)*
2. In the explainer→verifier→aggregator pattern, what is the verifier's actual job? *(Check whether the explainer's stated reasoning is supported by the source/answer text — overturn verdicts the evidence doesn't back, not re-grade independently.)*
3. Why set the explainer's temperature above 0 but the verifier's at 0 when using `Layer(repeat=3)`? *(The pool needs diverse explainer runs to average over; the verifier should be deterministic so it consistently applies the same check.)*
4. Why does Verdict's compound judge beat a single big reasoning judge on cost? *(It composes several cheap, focused small-model calls — judge-time compute scaled by architecture — instead of paying for one large reasoning model per verdict.)*
5. You're told to use OpenAI's hosted Evals platform for the capstone. What's the current guidance? *(The hosted Evals platform is deprecating — use Datasets + graders / the OSS `openai/evals` repo, or self-hostable tools like promptfoo / Langfuse, and pin what you can self-host.)*

### 📚 Resources

- [Verdict: A Library for Scaling Judge-Time Compute — arXiv 2502.18018](https://arxiv.org/abs/2502.18018) — the paper behind compound judges; read §on verification + aggregation primitives. Code: [github.com/haizelabs/verdict](https://github.com/haizelabs/verdict).
- [OpenAI — Working with evals guide](https://developers.openai.com/api/docs/guides/evals) — current Datasets+graders workflow; note the hosted Evals **platform** deprecation and the promptfoo migration path.
- [Langfuse — Evaluation overview](https://langfuse.com/docs/evaluation/overview) — self-hostable OSS observability+eval: LLM-as-judge on live traces, annotation queues, datasets/experiments (the Phoenix peer).
- [Anthropic — Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) — why agreement-with-human and versioned, calibrated judges are the load-bearing parts of an agent eval.

### ✅ Checkpoint

**Module 11 complete when:** your repo contains a Verdict explainer→verifier→aggregator compound judge plus a versioned judge YAML, and `RESULTS.md` reports both naive and compound Cohen's κ on the *same held-out human set* — with the compound judge's κ measured and at least one bias control (position swap or cross-family verifier) explicitly recorded.

---

## 🏆 Capstone — Phase 2 Eval Running in CI with PR Gates (~10 h)

This capstone is the deliverable that proves you're an eval automation
engineer. It's directly demoable in an interview.

### Goal

Take your Phase 2 eval suite. Wire it into a GitHub repo with CI that:
1. Runs a smoke eval on every PR; posts a sticky PR comment with pass-rate
   per (arm × model) plus current dataset hash, pinned versions.
2. Runs a full eval on push to `main`; updates `results.db`; commits the DB.
3. Runs the full eval on a nightly cron; opens a GitHub issue if regressions
   exceed thresholds.
4. Has hard-fail / warn-only gate logic with measured flakiness floor.
5. Includes a `pass_rate.png` chart updated on every nightly run.
6. Has documented dataset versioning + model pinning + framework pinning.

### Required artifacts

```
your-repo/
├── .github/workflows/
│   ├── evals-pr.yml         # smoke on PR
│   ├── evals-main.yml       # full on push to main
│   └── evals-nightly.yml    # full on cron + alerting
├── phase-3/
│   ├── requirements.txt     # ALL pinned
│   ├── sql_eval/
│   │   ├── dataset.py
│   │   ├── scorer.py
│   │   ├── snapshot_scorer.py
│   │   ├── task.py
│   │   ├── gate.py
│   │   ├── cost_gate.py
│   │   ├── persist.py
│   │   ├── ci_summary.py
│   │   ├── chart.py
│   │   ├── baseline_snapshot.json
│   │   ├── golden_snapshots.json
│   │   └── pass_rate.png    # auto-updated
│   ├── results.db           # auto-updated
│   ├── lab-*.md
│   └── README.md            # how to run locally, how CI works
└── REPORT.md                # Phase 3 capstone write-up
```

### REPORT.md grading rubric

| Section | Criteria | Pts |
|---|---|---|
| Architecture | Diagram of the 3 workflows + their interactions; explains design choices | 10 |
| Framework choice | Defends Inspect AI choice; names alternatives considered | 5 |
| Port quality | Phase 2 → Phase 3 numbers within 2pp; if not, explains why | 10 |
| PR gate demo | Screenshot of a real blocked PR + the comment that explained why | 10 |
| Flakiness floor | Measured value reported; thresholds chosen accordingly | 10 |
| Cost guardrails | Provider cap, workflow gate, concurrency, `max_tokens` all in place | 10 |
| Versioning | Model snapshot, framework, dataset hash all pinned + surfaced in PR comments | 10 |
| Snapshot tests | Working golden set; demonstrated catching a "style drift" change | 10 |
| Historical trends | `results.db` with ≥1 week of data; `pass_rate.png` embedded | 10 |
| Reproducibility | `git clone && make ci-local` reproduces the smoke run | 10 |
| Honest limitations | What this CI does NOT catch, ≥3 specific items | 5 |
| **Total** | | **100** |

**Passing score: 85.** This is one tier higher than Phase 2's capstone — by
now you're being evaluated as a senior engineer, not a student.

### How to submit

- Public GitHub repo (could be the same one as Phase 2, in `phase-3/`)
- README links: the workflow run history, the latest PR with the comment,
  the chart
- LinkedIn post: "I built a regression-gated AI eval suite in CI" with one
  screenshot of the PR comment + one of the pass-rate-over-time chart
- Optional: write a short blog post on the gate-design choices (which
  delta thresholds, how you measured flakiness). This is the post
  hiring managers screenshot.

### Time breakdown

| Activity | Hours |
|---|---|
| Get a clean repo + Phase 2 port (Module 5 lab) | 2 |
| Build PR-smoke workflow + sticky comment | 2 |
| Add gate.py + baseline snapshot | 1.5 |
| Measure flakiness floor + set thresholds | 0.5 |
| Add snapshot scorer + golden set | 1 |
| Build main + nightly workflows + results.db | 1.5 |
| Cost guardrails | 0.5 |
| Chart + README + REPORT.md | 1 |

### Example PR comment your CI should produce

```markdown
## 🤖 AI Eval Smoke (N=5)

| Task | Model | Pass | Pass-rate | Δ vs baseline |
|---|---|---|---|---|
| sql_baseline | gpt-4o-mini-2024-07-18 | 2 | 40% | — |
| sql_control | gpt-4o-mini-2024-07-18 | 4 | 80% | +5pp |
| sql_treatment | gpt-4o-mini-2024-07-18 | 5 | 100% | +10pp 🟢 |

- **Dataset hash:** `a3f1b9c2`
- **Inspect AI version:** `0.3.45`
- **Run cost:** $0.04 (budget $5.00)
- **Gate:** ✅ PASS (no arm below floor, no regressions ≥ -10pp)
- **Snapshot:** ✅ 5/5 canary outputs within similarity threshold

[Full logs ↗](https://github.com/.../actions/runs/...)
```

That comment is your interview demo. Make it look professional.

---

## 📚 Resources

### Must-read
- **Inspect AI docs (full)** — https://inspect.aisi.org.uk/
- **Inspect AI tutorial** — https://inspect.aisi.org.uk/tutorial.html
- **promptfoo getting started** — https://www.promptfoo.dev/docs/getting-started/
- **GitHub Actions for Python** — https://docs.github.com/en/actions/automating-builds-and-tests/building-and-testing-python
- **OpenAI: monitoring usage & setting limits** — https://platform.openai.com/docs/guides/production-best-practices

### Read existing CI'd eval pipelines (the gold standard for learning)
- **Inspect Evals repo** (CI runs on every PR) — https://github.com/UKGovernmentBEIS/inspect_evals/blob/main/.github/workflows/
- **promptfoo's own CI** — https://github.com/promptfoo/promptfoo/blob/main/.github/workflows/
- **OpenAI Evals registry CI** — https://github.com/openai/evals/tree/main/.github/workflows

### Essays
- **Eugene Yan, "Patterns for Building LLM-based Systems & Products"** — https://eugeneyan.com/writing/llm-patterns/ (covers eval CI)
- **Chip Huyen, "Building LLM applications for production"** — https://huyenchip.com/2023/04/11/llm-engineering.html (cost + evals)
- **Simon Willison, "LLM CLI"** — https://llm.datasette.io/ (alternative quick-iteration tool worth knowing)

### Tools you may add later
- **DVC** for proper dataset versioning — https://dvc.org/
- **MLflow** for hosted experiment tracking — https://mlflow.org/
- **Braintrust / Langfuse / Phoenix** — hosted alternatives; great UX but vendor lock-in

### Background on CI patterns this phase uses
- **The Fowler test pyramid (still applies)** — https://martinfowler.com/articles/practical-test-pyramid.html
- **Flaky test patterns** — https://www.fr2k.com/blog/flaky-tests/ (mental models port directly to LLM CI)

---

## 🐛 Phase 3 Pitfalls Master List

| Pitfall | Symptom | Module |
|---|---|---|
| Running full eval on every PR | Burn rate uncomfortable | 6 |
| No model snapshot pin | Pass-rate "drifts" mysteriously | 8 |
| FAIL_DELTA tighter than flakiness floor | Build flakes; team disables gate | 7 |
| No `max_tokens` | One runaway = $5 case | 9 |
| Unpinned framework | New release changes default scorer behavior | 8 |
| No baseline snapshot | Regression gate never triggers (or always does) | 7 |
| Storing eval history as Actions artifacts only | Lost across runs; can't trend | 9 |
| Forking PR with secrets | Security risk | 6 |
| Pushing results.db on every PR | Merge conflicts | 9 |
| Gate runs but doesn't comment on PR | Silent failure; team confused | 6, 7 |
| Snapshot threshold too tight | Build fails on every reword | 8 |
| Adopting 3 frameworks at once | Cargo-cult; nothing works | 2 |

---

## ✅ Phase Completion Checklist

You're ready for Phase 4 when **every** box is checked:

- [ ] My public repo's `phase-3/sql_eval/` mirrors Phase 2 in Inspect AI, with smoke runs green
- [ ] My CI runs on every PR, posts a sticky comment, and blocks merges on hard fail
- [ ] My nightly cron job has ≥7 rows in `results.db`
- [ ] `pass_rate.png` is embedded in my README and auto-updated by CI
- [ ] I have demonstrably caught one regression with the gate (PR linked from REPORT.md)
- [ ] My model IDs are snapshot-pinned; framework versions in requirements are pinned
- [ ] Dataset hash is computed + surfaced in PR comments
- [ ] Snapshot scorer detects "style-drift" changes; golden snapshots committed
- [ ] Cost gate is wired in CI; provider-level hard cap is set
- [ ] I can describe (in 60 seconds) the 3 things that change between eval runs and how I version each
- [ ] I have a 1-page REPORT.md or blog post that an interviewer could read
- [ ] I can localize a RAG failure to retrieval vs generation using the RAG triad + precision@k
- [ ] I built a compound judge and measured its agreement-with-human vs a naive single-prompt judge

All yes? → [Phase 4 — Agent Driver & Capture](./phase-04-driver-capture.md)

Any no? → don't move on. Phase 4 (driving Copilot CLI programmatically)
requires solid CI/automation muscles. Build them here first.

---

## 👨‍🏫 Instructor Notes (cohort / video delivery)

### Pacing for a 4-week cohort

- **Week 1:** Modules 1-3. Heavy on Inspect AI hands-on — pair students up
  to debug each other's first task. Mid-week milestone: smoke run green.
- **Week 2:** Modules 4-5. Promptfoo speed-run, then a long porting session.
  Module 5 lab is the big one; budget 6 hours.
- **Week 3:** Modules 6-7. Live workflow-debugging session ("watch me get a
  red workflow green") is the most valuable thing you'll do all phase.
- **Week 4:** Modules 8-9 + capstone. Capstone office hours; peer-review the
  PR comments.

### Common blockers (where learners get stuck)

| Blocker | Where | Unblock |
|---|---|---|
| Inspect AI scorer async confusion | Module 3 | Show the trivial sync-body-with-async-def pattern |
| GitHub Actions YAML quirks | Module 6 | Pair-debug live; never let a student burn >2h on YAML alone |
| Flakiness floor too high to set useful gates | Module 7 | Force `temperature=0`, model snapshot pinning, then re-measure |
| `results.db` merge conflicts in cohort PRs | Module 9 | Restrict DB commits to nightly job; never PR |
| Snapshot scorer thresholds | Module 8 | Demo with a real "innocuous prompt reword" → tune together |

### Demo tips for video format

- **Module 3 demo (Inspect AI from scratch):** screen-share the official
  docs while typing. Don't pre-write the file — viewers learn from your
  typos and corrections.
- **Module 6 demo (CI workflow):** plan to deliberately make 2 mistakes
  (missing secret, wrong path). The 'live debug' is half the lesson.
- **Module 7 demo (gate catching a regression):** prepare a "broken prompt"
  PR ahead of time. Switch tabs to show CI catching it.

### Grading rubric for cohort

Use the capstone rubric. Pass threshold = 85. Any below 85 returns for one
revision pass; failure to deliver after revision blocks Phase 4 access.

### Suggested slide structure (per module)

1. Hook (1 slide)
2. 60-second answer (1 slide)
3. Why testers care / deep-dive (3-5 slides)
4. Live demo (10-20 min, screen recording)
5. Lab spec (1 slide)
6. Common mistakes (1 slide)
7. Quiz (1 slide, hold for live discussion)

---

**You're ready when:** a senior engineer at your company asks "where do
we see eval results?" and you can point them to a URL.

→ [Phase 4 — Agent Driver & Capture](./phase-04-driver-capture.md)
