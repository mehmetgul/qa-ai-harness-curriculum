# Phase 1 — AI-Native Engineering: Agentic Dev-Tool Mastery

> **Bootcamp Phase 1** · 3–4 weeks · ~32 hours · 9 modules + capstone
> **Prereq:** Phase 0 complete (you understand tokens, tool-calling, and the agent loop). You also need a terminal, a GitHub account, and access to an agentic coding CLI — **Claude Code** is our daily driver (Pro/Max subscription or an API key).

---

## 👋 Welcome to Phase 1

Phase 0 taught you what an LLM *is*. Phase 1 makes you **dangerous with one** — not by typing better prompts, but by operating an agentic toolchain the way a senior automation engineer operates a CI system: with memory, skills, sub-agents, hooks, tool servers, and headless automation.

Here's the thing most people miss: **the engineer who masters these tools and the engineer who can test these tools are the same person.** Every feature you learn to *wield* in this phase — the agent loop, tool contracts, memory, sub-agent orchestration, MCP servers, trace capture — is a feature you'll later have to *measure and break* in Phases 4–7. You cannot deeply test an agent you've never driven to its limits. So this phase does double duty: it makes you 5–10× faster today, and it gives you the inside-out understanding of agents that the rest of the bootcamp builds on.

We teach **Claude Code first** because it has the most complete, best-documented agentic surface, and then we map every concept onto the peer tools (Codex CLI, Cursor, Gemini CLI, Copilot CLI) — because in 2026 the important pieces (MCP, the `SKILL.md` skills format, hooks) are **portable across all of them**. Your investment here is not tool-locked.

### 🎯 What you'll be able to do at the end of this phase

- Operate Claude Code fluently: the agent loop, plan mode, slash commands, permission modes, and `settings.json`
- Encode your team's conventions as **memory** (`CLAUDE.md`) and reusable **Skills** (`SKILL.md`) so the agent starts every session already knowing your repo
- Orchestrate **sub-agents** in parallel (with model routing and git-worktree isolation) instead of babysitting one conversation
- Connect and **build a Model Context Protocol (MCP) server**, and understand why MCP is the integration standard of 2026
- Enforce deterministic quality gates with **hooks**, and run Claude **headless** (`claude -p` / the Agent SDK) inside CI
- Practice **spec-driven development** with real verification loops ("prove it works")
- Choose the right agentic tool for a job and explain the trade-offs in an interview

### 🪜 Where are you now? The agentic-productivity ladder

Before diving in, locate yourself. This ladder (adapted from a widely-used engineering AI-adoption model) describes four levels of leverage. Phase 0 got you onto it; **Phase 1's job is to carry you to Level 3.** The testing rigor in Phases 4–7 is the specialization that sits *above* it.

| Level | You are a… | How you work | You've reached it when… | Modules |
|---|---|---|---|---|
| **0 — Consumer** | codebase GPS user | Ask AI questions, copy-paste, read explanations. No delegation. | You can map an unfamiliar repo faster with AI than by hand — and you *never* paste secrets. | (Phase 0) |
| **1 — Co-pilot** | a pilot with a co-pilot | Structured prompts for small, reviewable tasks; one focused session; you stay in the driver's seat. | You get useful output in 1–3 iterations and always run/verify before committing. | 1–2 |
| **2 — Architect** | a senior delegating to a sharp intern | Plan-before-code; hand a *scoped* task to one agent end-to-end; give it memory, skills, and tools. | You can scope a bounded task, design against its failure modes, and walk away with confidence. | 2–6, 8 |
| **3 — Orchestrator** | a one-person software factory | Coordinate role-based sub-agents (planner / implementer / reviewer) into sliced, reviewable PRs; reuse runbooks. | You run a repeatable multi-agent workflow that raises throughput *without* lowering the quality bar. | 4, 7, capstone |

> **Tester's note:** this ladder is about *wielding* agents. The reason we climb it here — before the eval phases — is that **you can't rigorously test a level of autonomy you've never operated.** A Level-3 orchestrator understands agent failure modes from the inside, which is exactly what makes the Phase 4–7 harness work land.

### ⏱️ Time budget

| Modules | Hours |
|---|---|
| Module 1 — The Agentic Shift: from prompting to engineering | 2 h |
| Module 2 — Claude Code core: loop, plan mode, slash commands, settings | 3 h |
| Module 3 — Memory & Skills | 4 h |
| Module 4 — Sub-agents & orchestration | 3.5 h |
| Module 5 — MCP for power users | 4 h |
| Module 6 — Hooks & deterministic automation | 3 h |
| Module 7 — Headless mode & the Agent SDK | 3.5 h |
| Module 8 — Spec-driven development & verification loops | 3 h |
| Module 9 — The peer landscape (Codex / Cursor / Gemini / Copilot) | 2 h |
| **Capstone — Your Agentic Toolkit** | 4 h |
| **Total** | **32 h** |

### 🧰 What to have open while learning

- A terminal + VS Code (or your editor)
- **Claude Code** installed and authenticated — https://code.claude.com/docs
- The official docs in a browser tab — you'll reference them constantly this phase
- A throwaway practice repo (so hooks/skills/sub-agents have something to act on)
- Your Phase 0 repo (you'll use Claude Code to extend it)

### 💰 API cost budget for this phase

| Item | Est. cost |
|---|---|
| Interactive Claude Code use (covered by Pro/Max sub, or ~$5–10 API) | $0–10 |
| MCP server lab (Module 5) | ~$1 |
| Headless/SDK labs (Module 7) | ~$2 |
| Capstone build + instrumentation | ~$3 |
| **Total Phase 1** | **~$5–15** |

> If you're on a Claude Pro/Max subscription, most interactive use is included; headless/SDK and the capstone instrumentation use metered API tokens, so keep a spend cap set.

---

## Module 1 — The Agentic Shift — From Prompting to Engineering (~2h)

> 🎥 *Video module — recommended length: 14 min*

### 🪝 The hook

Two testers get the same ticket: *"Login form accepts empty submissions — add validation and a regression test."*

**Tester A** opens a chat window. Pastes the form component. Asks "add validation." Gets back a plausible-looking diff. Pastes it into the file. It references a `validateEmail` helper that doesn't exist in this repo. Pastes the error back. Gets a fix. The test it wrote imports `pytest` but the repo uses `vitest`. Twenty minutes of copy-paste ping-pong, three wrong assumptions, still no green test.

**Tester B** types one line into a configured Claude Code session and walks to get coffee:

```
fix the empty-submission bug in the login form and add a regression test that proves it
```

By the time they're back: the agent read the component, found the existing `vitest` setup, grepped for the validation pattern already used elsewhere in the codebase, wrote the fix, ran `vitest`, watched it fail, adjusted, ran it again green, and left a clean diff staged for review.

Same model. Same ticket. The difference isn't the prompt — it's that Tester B stopped *chatting with an AI* and started *operating an agentic system*. That gap is what this entire phase closes. And here's the part that matters for where this bootcamp is going: the muscle you build operating these agents is the **exact** muscle you'll need to *test* them in Phases 4–7. You can't write a fair eval for a system you've only ever talked to. You have to have driven one from the inside.

### 🧠 The 60-second answer

You are leaving **prompt engineering** (wordsmithing one message) and entering **context engineering** (controlling *everything the model sees* on every step of a loop).

```
        PROMPTING                          ENGINEERING AN AGENT
   ┌──────────────────┐            ┌───────────────────────────────────┐
   │  you  →  prompt  │            │  system prompt + tools + history  │
   │       ↓          │            │  + retrieved files + project rules│
   │  model →  text   │            │              ↓                    │
   │       ↓          │            │   model decides → calls a TOOL    │
   │  you copy-paste  │            │              ↓                    │
   └──────────────────┘            │   tool runs → returns OBSERVATION │
     one shot, you are             │              ↓                    │
     the runtime                   │   model reads result → repeats    │
                                   │     (loop until task done)        │
                                   └───────────────────────────────────┘
```

The agent loop is the whole game:

| Step | What happens | Who controls it |
|---|---|---|
| **Model** | reads its full context, decides next action | the model |
| **Tool call** | e.g. `Read`, `Grep`, `Edit`, `Bash(vitest)` | the model *chooses*, you *gate* |
| **Observation** | the tool's real output (file text, test output, errors) | the environment — ground truth |
| **Repeat** | new observation appended to context, loop continues | until done or stopped |

**Prompt engineering** optimizes the wording of step 1. **Context engineering** optimizes the *inputs to every iteration* — which tools exist, what's in the system prompt, what history is retained, what gets retrieved. Anthropic frames it as the natural evolution: *"context engineering is the set of strategies for curating and maintaining the optimal set of tokens during LLM inference"* — not just the prompt, but everything in the window across the whole loop. (See *Effective context engineering for AI agents*.)

### 💡 Why this makes you faster (and a better agent tester)

| Capability | Productivity payoff vs. naive prompting | How it pays off TESTING agents (Phases 4–7) |
|---|---|---|
| **The agent runs its own loop** | No copy-paste runtime. It reads, edits, runs tests, reads errors, retries — unattended. 5–10x on multi-step tasks. | A trace *is* a loop. You'll capture and assert on `model → tool → observation → repeat` because you've lived inside it. |
| **Tools = ground truth** | The agent verifies against real test output, not its own guess. Fewer hallucinated APIs. | Tool calls are the highest-signal thing to evaluate. You'll learn that "did it call the right tool with the right args?" beats grading prose. |
| **Context is controllable** | You decide what the model sees (CLAUDE.md, retrieved files, tool results) → fewer wrong assumptions about your stack. | Most agent failures are context failures (wrong/missing/poisoned context), not "dumb model." You'll debug evals by inspecting context, not vibes. |
| **Permission gates** | You choose what runs unattended vs. what needs a human. Safe autonomy. | The exact seam where you'll inject test harnesses, mocks, and assertions later. |

The Selenium bridge: you already know that a flaky `click()` is usually not the model of the page being wrong — it's a **timing/context** problem (element not yet in the DOM, stale reference). Agent failures are the same shape. The model is rarely "too dumb." It was handed the wrong context at the wrong step. Learning to *engineer* the context now is learning to *diagnose* it later.

### 🧠 Deep dive — context engineering vs. prompt engineering, concretely

When you "engineer the context" in Claude Code, here is the literal list of levers you control — none of which exist in a plain chat box:

- **System prompt + project rules** — `CLAUDE.md` at repo root is auto-loaded into context every session. "We use vitest, not pytest. Never touch `/legacy`." That one file kills the most common class of wrong assumption. (Module 5 goes deep.)
- **Tools available** — `Read`, `Grep`, `Glob`, `Edit`, `Bash`, plus MCP servers and custom Skills. Restrict with `--tools "Bash,Edit,Read"` or `--allowedTools` to shrink the action space when you want determinism.
- **History / conversation state** — what stays in the window across loop iterations. `/clear` resets it; long sessions get compacted. You control whether the agent remembers the last 40 tool calls or starts fresh.
- **Retrieved context** — files the agent pulls in *during* the loop via `Grep`/`Read`, not stuffed up front. This is "just-in-time" retrieval and it's why an agent scales to a 5,000-file repo it could never fit in one prompt.

> Anthropic's *Building effective agents* draws the line cleanly: a **workflow** has predefined code paths; an **agent** "dynamically directs its own processes and tool usage." Claude Code is an agent. Your job shifts from *writing the steps* to *engineering the environment the agent steps through*.

The mental reframe: in naive prompting **you are the runtime** — you run the tools (copy the error, paste it back), you hold the state (in your head and scrollback). In an agentic system **the loop is the runtime** and you are the **operator + reviewer**. Faster, and a far better vantage point for later writing the evals that score that loop.

### 🎥 DEMO — Install Claude Code and run one real task, narrating the loop

**1. Install** (Windows PowerShell — pick your platform):

```powershell
irm https://claude.ai/install.ps1 | iex
```

```bash
# macOS / Linux / WSL
curl -fsSL https://claude.ai/install.sh | bash
```

**2. Drop into a real project and start a session:**

```bash
cd path/to/your/project
claude
```

First run prompts you to log in (Pro/Max/Team/Enterprise or Console). Type `/login` later to switch accounts.

**3. Give it the project rules it needs** — let the agent generate a starting `CLAUDE.md`:

```text
/init
```

This writes a `CLAUDE.md` at the repo root that's loaded into context on every future session. Open it, and add the one line that prevents the Tester-A disaster:

```markdown
## Testing
- This project uses **vitest**. Run tests with `npx vitest run`. Do NOT use pytest/jest.
```

**4. Run one real, multi-step task** and *watch the loop scroll by*:

```text
find the function with the lowest test coverage, write one unit test for it,
run the test suite, and show me the result
```

**5. Narrate what you see** (this is the whole point of the demo). The agent will:

```
  Glob   **/*.test.{js,ts}      → observation: existing test files
  Grep   "export function"      → observation: candidate functions
  Read   src/utils/parse.ts     → observation: file contents
  Edit   src/utils/parse.test.ts → (asks permission) → you approve
  Bash   npx vitest run          → observation: 1 passed
```

Each line is `model → tool call → observation`, then the model reads the observation and decides the next step. That's the agent loop, live. When `Edit` or `Bash` wants to run, Claude Code **pauses for permission** — approve once, or press `Shift+Tab` to cycle permission modes (`default → acceptEdits → plan → ...`) for the session.

**6. (Optional) See the loop as raw data** — run the same task in print mode with the full event stream. This is a sneak preview of Phase 4 trace capture:

```bash
claude -p "find the lowest-coverage function and add one test" \
  --output-format stream-json --verbose
```

Every model turn and every tool call comes out as JSON events. You won't parse it today — just notice that the loop is *fully observable as structured data*. That observability is exactly what makes agents testable.

### 🧪 LAB 1.1 — Drive one task end-to-end and log every tool call (45 min)

**Goal:** experience the loop as an operator, and produce the first artifact of this entire bootcamp — a hand-written trace. This is the manual version of what you'll automate in Phase 4.

1. Pick a small real repo (yours, or clone any small project you understand). `cd` in and run `claude`.
2. Run `/init` to generate `CLAUDE.md`. Add **one** project-specific rule (test runner, a dir to avoid, the lint command — whatever's true for your repo).
3. Give the agent **one genuinely multi-step task** — something that forces at least 4 tool calls. Good examples:
   - "Add input validation to `<some function>` and write a test that proves the bad input is now rejected."
   - "Find the TODO comments, pick the easiest one, implement it, and run the tests."
4. **Do not** intervene except to approve permissions. Let the loop run.
5. As it runs, keep a file `tasks/trace-lab1.md` and log **every tool call** by hand, one row per step:

```markdown
# Lab 1.1 — Manual trace
Task: "<the exact task you gave it>"

| # | Tool      | Input (summary)         | Observation (summary)        |
|---|-----------|-------------------------|------------------------------|
| 1 | Grep      | "def validate"          | 2 matches in forms.py        |
| 2 | Read      | forms.py                | got the function body        |
| 3 | Edit      | forms.py (+6 lines)     | approved                     |
| 4 | Bash      | npx vitest run          | 1 failed: wrong error msg    |
| 5 | Edit      | forms.py (fix message)  | approved                     |
| 6 | Bash      | npx vitest run          | 3 passed ✅                  |
```

6. At the bottom, write **3 sentences**: where did the agent *retry* after a failed observation? That self-correction loop is the thing naive prompting can't do — and the thing you'll later write evals to score.

**Deliverable:** `CLAUDE.md` (with your rule) + `tasks/trace-lab1.md` committed to the repo. Commit message: `lab1: first manual agent trace`.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Treating Claude Code like a chat box — pasting code in, copying diffs out | Slow, wrong-stack assumptions, you're still the runtime | Let it use its **tools**. `cd` into the repo and let it `Read`/`Grep`/`Bash` for itself. |
| No `CLAUDE.md` | Agent assumes pytest/npm/wrong framework | Run `/init`, add the 2–3 rules that are actually true about your repo. |
| Approving everything blindly with `--dangerously-skip-permissions` on day one | Agent runs `Bash` you didn't read; surprise file deletes | Start in `default` mode. Read each `Bash`/`Edit` gate until you trust the pattern. |
| Optimizing the *wording* of one giant prompt | Marginal gains, still brittle | The leverage is in **context** (rules + tools + what's retrieved), not phrasing. Shorten the prompt, engineer the environment. |
| Never looking at the tool calls | You can't tell *why* it succeeded or failed | Watch the loop. The tool-call sequence is the ground truth — and your future eval target. |

### ❓ Quiz

1. In one sentence, what is the difference between prompt engineering and context engineering? *(Prompt engineering optimizes the wording of a single message; context engineering controls everything the model sees on every iteration of the loop — system prompt, tools, history, and retrieved context.)*
2. Name the three repeating stages of the agent loop. *(Model decides → tool call → observation, then repeat.)*
3. Why is a tool's observation considered "ground truth" in a way the model's own text is not? *(It's the real output of the environment — actual file contents, real test results — not the model's prediction, so it can correct the model's assumptions.)*
4. What file does `/init` create, and why does it kill the most common class of failure? *(`CLAUDE.md` at the repo root, auto-loaded into context every session; it states real project facts like the test runner, so the agent stops guessing the wrong stack.)*
5. Per Anthropic's *Building effective agents*, what distinguishes an agent from a workflow? *(A workflow follows predefined code paths; an agent dynamically directs its own process and tool usage.)*
6. Why does operating these agents make you a *better* agent tester later? *(Agent evals score the model → tool → observation loop; you can only write fair assertions about a loop you've driven and inspected from the inside.)*

### ✅ Checkpoint

**Module 1 complete when:** you have a repo containing a `CLAUDE.md` (with at least one true project-specific rule) and a committed `tasks/trace-lab1.md` that logs every tool call from one end-to-end agentic task you ran unattended — including at least one row where the agent **retried after a failed observation**.

---

## Module 2 — Claude Code Core: The Loop, Plan Mode, Slash Commands & Settings (~3h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

Watch a junior automation engineer get handed a flaky test suite. They type *"fix the failing checkout test"* and hit enter. Claude reads one file, guesses, edits three more, runs the suite, breaks two passing tests, edits again, re-runs… 40k tokens later it's further from green than when it started. Sound familiar? It's the same anti-pattern as opening Selenium IDE and recording clicks until something turns green — motion without a model of the system.

Now the same engineer, same suite, one change: they press **Shift+Tab** twice into **plan mode** first. Claude reads the page object, the fixture, the config — touching *nothing* — and comes back with: "The test fails because the fixture seeds a logged-out session but the test assumes a cart. Two-line fix in `conftest.py`. Here's the plan." Approve, execute, green on the first run. **Half the tokens, one-tenth the rework.** That gap — research-then-act vs. flail-then-apologize — is the entire daily-driver skill set of this module.

### 🧠 The 60-second answer

Claude Code is a REPL wrapped around an agent loop. You drive it with three dials:

```
┌─────────────────────────────────────────────────────────────┐
│  THE LOOP:  prompt → Claude reads/plans → proposes action    │
│             → permission gate → tool runs → repeat → done    │
└─────────────────────────────────────────────────────────────┘
         ▲                    ▲                      ▲
   SLASH COMMANDS        PERMISSION MODE          SETTINGS
   (/plan /clear         (default/acceptEdits/    (.claude/
    /compact /rewind)     plan — Shift+Tab)        settings.json)
```

| Dial | What it controls | How you set it |
|---|---|---|
| **Permission mode** | How much Claude can do before asking you | `Shift+Tab` to cycle, or `--permission-mode`, or `defaultMode` in settings |
| **Slash commands** | Session control (clear context, plan, config, recover) | Type `/` at the prompt |
| **settings.json** | Persistent config: model, env, permissions, hooks | Files in `~/.claude/` and `.claude/`, layered by precedence |

The skill is knowing which dial to turn *before* you ask for the change — not after it goes wrong.

### 💡 Why this makes you faster (and a better agent tester)

| Feature | Productivity payoff vs naive prompting | Pays off later when TESTING agents (Phases 4–7) |
|---|---|---|
| **Plan mode** | Claude explores read-only and shows its plan before burning tokens on edits; you catch wrong assumptions for free | You'll force agents-under-test into a "propose-before-act" contract and assert on the *plan*, not just the diff |
| **Permission modes** | `acceptEdits` for trusted loops, `default` for sensitive work — no babysitting every `mkdir` | Permission gates are the seam where you inject approvals/denials to test how an agent handles being told "no" |
| **Slash commands** (`/clear`, `/compact`) | Context hygiene = cheaper, sharper runs; stale context is the #1 cause of dumb answers | Reproducible eval runs need a clean context boundary — `/clear` is your "fresh fixture" |
| **settings.json precedence** | Repo-pinned model + permissions = every teammate (and CI) runs the same Claude | Eval harnesses are settings files. Pinning model/permissions per-suite is exactly how you make agent runs deterministic |
| **Checkpoints / `/rewind`** | Recover from a bad path in 2 keystrokes instead of `git reset` archaeology | "Restore code, keep conversation" is how you A/B two agent approaches from the same branch point |

The Selenium bridge: settings.json is your `pytest.ini` / `conftest.py`. Plan mode is a dry-run / `--collect-only`. `/rewind` is a savepoint. You already think this way — you're just moving it up to the agent layer.

### 🧠 Deep dive — the permission modes (verified against the docs)

There are six modes. You'll live in the first three.

| Mode | Runs without asking | Use it for |
|---|---|---|
| `default` | Reads only | Getting started, sensitive work |
| `acceptEdits` | Reads + file edits + common FS commands (`mkdir`, `touch`, `mv`, `cp`, `rm`…) in the working dir | Iterating on code you're actively reviewing |
| `plan` | Reads only — **and proposes a plan instead of editing** | Exploring a codebase before changing it |
| `auto` | Almost everything, with a background safety classifier | Long tasks (requires a recent version + supported model) |
| `dontAsk` | Only pre-approved (`allow`-listed) tools | Locked-down CI |
| `bypassPermissions` | Everything — no prompts | Isolated containers/VMs **only** |

Switching:
- **In-session:** press `Shift+Tab` to cycle `default → acceptEdits → plan`. The current mode shows in the status bar (`⏵⏵ accept edits on`, etc.).
- **At startup:** `claude --permission-mode plan` (the same flag works with `-p` for headless runs).
- **As a project default:** set `permissions.defaultMode` in settings (next section).

> Note: `acceptEdits` only auto-approves edits to paths **inside** the working directory. Writes to *protected paths* (`.git`, `.claude`, `.vscode`, …) still prompt in every mode except `bypassPermissions`. That's a safety feature, not a bug.

### 🧠 Deep dive — settings.json files & precedence

Claude Code reads configuration from layered files. **Lowest precedence first; each layer overrides the ones above it:**

```
~/.claude/settings.json              (user — all your projects)        ← lowest
  └─ .claude/settings.json           (project — checked into git)
       └─ .claude/settings.local.json (local — gitignored, just you)
            └─ CLI flags (--model, --permission-mode …)               (session)
                 └─ managed-settings.json (enterprise/IT policy)       ← highest, unoverridable
```

> ⚠️ One exception that bites people: **permission rules MERGE across scopes** instead of overriding. Your user-level `allow` list and the project `allow` list are *combined*, not replaced. Scalar values like `model` override normally; `permissions.allow/deny/ask` accumulate.

Keys you'll set most often:

| Key | What it does |
|---|---|
| `model` | Default model for new sessions (read once at start; use `/model` to switch mid-session) |
| `env` | Env vars applied to every session + spawned subprocesses |
| `permissions.defaultMode` | Starting permission mode (`"plan"`, `"acceptEdits"`, …) |
| `permissions.allow` / `deny` / `ask` | Rule arrays, e.g. `"Bash(npm run test:*)"`, `"Read(./.env)"` |
| `cleanupPeriodDays` | How long session/checkpoint files are kept (default 30) |
| `$schema` | Add `"https://json.schemastore.org/claude-code-settings.json"` for editor autocomplete |

> Theme is a personal preference set via `/config` (`/config theme=dark`), not typically a project setting — keep it in your user config, not the repo.

### 🎥 DEMO — Plan-mode session, then execute, with a pinned project config

We'll take a tiny repo from zero config to a clean plan→execute loop.

**1. Create a project settings file** so everyone (and CI) runs the same Claude. From your repo root:

```bash
mkdir -p .claude
```

Then write `.claude/settings.json`:

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "model": "claude-sonnet-4-6",
  "permissions": {
    "defaultMode": "plan",
    "allow": [
      "Bash(pytest:*)",
      "Bash(python -m pytest:*)",
      "Read(./**)"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)"
    ]
  }
}
```

This pins the model, **starts every session in plan mode**, pre-approves the test runner, and hard-blocks secrets. Commit it — it's now part of the repo's contract.

**2. Launch Claude Code** in the repo:

```bash
claude
```

The status bar should show plan mode (because `defaultMode: "plan"`). If you launched elsewhere without the setting, just press `Shift+Tab` twice to reach it, or start with `claude --permission-mode plan`.

**3. Ask for a real change while in plan mode:**

```
Find why test_checkout_total fails and propose the smallest fix.
Do not edit anything yet.
```

Claude reads the test, the module under test, and fixtures — **touching nothing** — then returns a plan: root cause + the exact files/lines it intends to change.

**4. Review and approve.** When Claude presents the plan it asks how to proceed. Pick an approve option — e.g. *Approve and accept edits* (switches the session to `acceptEdits` so it can apply the diff) or *Approve and review each edit manually*. To keep iterating instead, choose *Keep planning* and give feedback. (Press `Ctrl+G` to open the plan in your editor and tweak it first.)

**5. Execute and verify.** Claude applies the fix and runs the pre-approved `pytest` without a permission prompt (thanks to the `allow` rule). You watch it go green.

**6. Inspect or change config live** without leaving the session:

```
/config
```

or set a single key inline:

```
/config model=sonnet
```

**7. Clean the slate for the next task** (keeps project memory, drops stale context):

```
/clear
```

### 🎥 DEMO — Recover from a bad path with `/rewind`

Say the approved plan turned out wrong and Claude has now edited four files into a worse state.

1. Press **`Esc` twice** (with the input box empty) — or type `/rewind`. The rewind menu lists every prompt from the session.
2. Select the prompt from *before* the bad edits.
3. Choose an action:
   - **Restore code and conversation** — full revert, like the detour never happened.
   - **Restore code** — undo the file changes but **keep the conversation** (great for "wrong code, right discussion").
   - **Restore conversation** — keep the files, rewind the chat.
4. Re-prompt from the clean checkpoint.

> Checkpoints are created automatically before each edit and on every prompt, and persist across sessions. **But:** they do **not** track files changed by *bash commands* (`rm`, `mv`, `cp`) — only edits made through Claude's file-editing tools. Checkpoints are session-level undo, **not** a replacement for git. Commit your known-good states.

### 🧪 LAB 2.1 — Pin a repo and drive one change through plan→execute (40 min)

**Deliverable:** a committed `.claude/settings.json` plus evidence of a plan-mode-first change.

1. Pick a small real repo of yours (a test suite or utility is ideal).
2. Create `.claude/settings.json` that:
   - pins a `model`,
   - sets `permissions.defaultMode` to `"plan"`,
   - `allow`s your test runner (e.g. `"Bash(pytest:*)"` or `"Bash(npm run test:*)"`),
   - `deny`s reading `.env` / secrets.
   - includes the `$schema` line.
3. Launch `claude`, confirm the status bar shows plan mode.
4. Ask for a **specific, small** change ("rename X to Y and update its one caller", or "fix failing test Z") with an explicit *"propose first, don't edit"* instruction.
5. Read the plan. Approve it. Let Claude execute and run the tests.
6. Commit **both** the `.claude/settings.json` and the actual code change. In the commit body, paste the one-line root cause from Claude's plan.

**Done when:** `git log` shows one commit containing your settings file and a working change, and you can state in one sentence why plan mode caught (or would have caught) something a naive prompt would have missed.

### 🧪 LAB 2.2 — Break it on purpose, then `/rewind` (15 min)

1. In the same repo, in `acceptEdits` mode, deliberately ask for a **bad** change ("delete the error handling in `parse()`").
2. Let it apply. Run the tests; watch them fail.
3. Press `Esc` `Esc` → **Restore code** (keep the conversation).
4. Confirm the files are back and tests pass again.
5. Write two sentences in `tasks/lessons.md`: what `/rewind` restored, and the one thing it could NOT have undone (hint: bash-command file changes).

**Done when:** the repo is back to green via rewind — not via `git checkout` — and your note correctly names the rewind limitation.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Asking for edits in `default`/naive mode and letting Claude flail | High token burn, edits-then-reverts, broken passing tests | `Shift+Tab` into **plan mode** first; approve a plan before any edit |
| Putting `permissions.allow` in user settings expecting the project to override it | Unexpected commands run in a "locked-down" repo | Remember **permissions MERGE across scopes** — tighten with `deny` (deny wins) or use managed settings |
| Treating `/rewind` as full undo | "I `rm`'d a file and rewind won't bring it back" | Checkpoints only track Claude's *edit-tool* changes, not bash FS commands — commit to git for real safety |
| Letting one giant context run for hours | Slow, vague, expensive answers | `/compact` to summarize mid-task, `/clear` between unrelated tasks |
| Inventing the model name or a permission rule | Session ignores your config; rules don't match | Use exact strings: `Bash(<cmd>:*)` syntax, real model IDs; run `/config --help` to see settable keys |

### ❓ Quiz

1. You're about to make a wide, risky refactor and want Claude to investigate without changing a single file. Which mode, and how do you enter it two ways? *(Plan mode — press `Shift+Tab` to cycle into it, or launch with `claude --permission-mode plan` / set `permissions.defaultMode: "plan"`.)*
2. Your user `settings.json` allows `Bash(curl:*)` but the project should never allow it. Does setting an empty project `allow` list block curl? *(No — `allow` rules merge across scopes, they don't override. Add a `deny` rule, e.g. `"Bash(curl:*)"`; deny takes precedence.)*
3. Order these from lowest to highest precedence: CLI flags, `.claude/settings.local.json`, `~/.claude/settings.json`, managed settings, `.claude/settings.json`. *(user `~/.claude/settings.json` < project `.claude/settings.json` < `.claude/settings.local.json` < CLI flags < managed settings.)*
4. Claude edited four files down a dead end. What's the fastest recovery that keeps the conversation but reverts the code? *(`Esc Esc` (or `/rewind`) → "Restore code".)*
5. Name one thing checkpointing/`/rewind` cannot undo. *(File changes made by bash commands like `rm`/`mv`/`cp`, or external/manual edits outside the session.)*

### ✅ Checkpoint

**Module 2 complete when:** your repo has a committed `.claude/settings.json` (pinned model + `defaultMode: "plan"` + an `allow`'d test runner + a secrets `deny`), you have driven at least one real change through a plan→approve→execute loop, and you have recovered a deliberately broken state using `/rewind` (not git) — with the rewind limitation noted in `tasks/lessons.md`.

---

## Module 3 — Memory & Skills — Make Claude Already Know Your Stuff (~4h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

You spent twenty minutes the first time telling Claude how your test suite runs: "we use `pytest -m 'not slow'`, the markers live in `pyproject.toml`, never touch `tests/fixtures/golden/`, PRs go through `gh pr create --base develop`." Good session. Then you closed the terminal.

Next morning, fresh context window. Claude proposes `npm test` (this is a Python repo), edits a golden fixture "to make the test pass," and opens a PR against `main`. You re-type the same twenty minutes.

That is the Selenium equivalent of re-writing your `conftest.py` and page objects at the start of every single test run. You don't do that. You wrote them once, committed them, and every run picks them up. Memory and Skills are `conftest.py` and your page-object library for the agent: write the conventions and the repeatable workflows **once**, commit them, and every future session — yours or a teammate's — starts already knowing your stuff.

### 🧠 The 60-second answer

Two mechanisms, two jobs:

| | **CLAUDE.md (Memory)** | **Agent Skill (SKILL.md)** |
|---|---|---|
| Holds | Always-true *facts*: stack, conventions, off-limits dirs | A repeatable *procedure*: "run our suite," "open a PR our way" |
| Loaded | **Every** session, in full, at startup | Metadata (~name+description) at startup; **body only when invoked** |
| Cost | Recurring token cost every session — keep it tight | ~Free until used (progressive disclosure) |
| Invoke | Automatic (it's just context) | `/skill-name`, or Claude auto-loads when the description matches |
| Lives in | `./.claude/CLAUDE.md` (team) + `~/.claude/CLAUDE.md` (you) | `.claude/skills/<name>/SKILL.md` (team) or `~/.claude/skills/` (you) |

```
SESSION START
  ├── managed policy CLAUDE.md   (org, if any)
  ├── ~/.claude/CLAUDE.md        ← your cross-project meta-rules
  ├── ./.claude/CLAUDE.md        ← this project's facts        } loaded in FULL
  └── skill metadata (name + description only, ~tiny)
        └── /run-our-suite  →  SKILL.md body loads ON DEMAND   } loaded LAZILY
```

Rule of thumb: **a fact that is always true → CLAUDE.md. A procedure with steps → a Skill.** When a CLAUDE.md section grows into a numbered checklist, that's the signal to move it out into a Skill.

### 💡 Why this makes you faster (and a better agent tester)

| Feature | Productivity payoff vs naive prompting | Pays off when TESTING agents (Phases 4–7) |
|---|---|---|
| Project `CLAUDE.md` | Stop re-explaining stack/conventions every session | The harness-under-test's CLAUDE.md *is* part of its behavior — you'll diff agent runs with it present vs absent |
| Personal `~/.claude/CLAUDE.md` | Your meta-rules (e.g. "never push without approval") follow you across every repo | Models how *system-prompt-level context* shifts agent decisions — a variable you'll control in evals |
| Skills (progressive disclosure) | A 400-line runbook costs ~0 tokens until invoked | Skills are deterministic, *versionable* capability units — perfect eval fixtures: same skill, measure pass-rate with vs without |
| Skill `description` quality | Claude triggers the right workflow on a vague ask | This is literally a **retrieval/triggering eval**: does the agent select the correct tool? You'll measure exactly this later |
| `allowed-tools` in a skill | Fewer permission prompts on trusted workflows | Teaches the blast-radius mindset you'll use to sandbox agents-under-test |

The Selenium bridge: CLAUDE.md is your `conftest.py` / config (always loaded, sets the world). A Skill is a reusable **page object or fixture** — a named, parameterized procedure you call when you need it, not code you paste into every test.

### 🧠 Deep dive — the CLAUDE.md hierarchy (treat it as production code)

CLAUDE.md files load by walking from broad to specific, and they **concatenate** (they don't override each other). Load order, broadest first:

| Scope | Exact path | Put here |
|---|---|---|
| Managed policy | Win: `C:\Program Files\ClaudeCode\CLAUDE.md` · macOS: `/Library/Application Support/ClaudeCode/CLAUDE.md` · Linux/WSL: `/etc/claude-code/CLAUDE.md` | Org-wide rules (IT-managed) |
| **User (you)** | `~/.claude/CLAUDE.md` | Cross-project meta-rules: "ask before pushing," personal tooling |
| **Project (team)** | `./CLAUDE.md` **or** `./.claude/CLAUDE.md` | Stack, conventions, architecture, off-limits dirs |
| Local (private) | `./CLAUDE.local.md` (gitignore it) | Your private per-repo notes |

Key facts that change how you write them (from the official docs):

- **CLAUDE.md loads in full, every session.** It is a recurring token cost. Target **under ~200 lines** per file; longer files reduce adherence.
- It is **context, not enforcement.** "Don't touch `migrations/`" is a strong hint, not a hard block. To *guarantee* a block, use a `PreToolUse` hook (Module on hooks), not CLAUDE.md.
- **Prune it like production code.** Stale rules and contradictions are worse than nothing — if two lines conflict, Claude picks one arbitrarily. Code review your CLAUDE.md.
- **Imports** with `@path` pull other files in (`See @README` , `@package.json`). Imports help *organization* but **do not reduce context** — imported files still load at launch (max depth 4 hops). To mention a path *without* importing, wrap it in backticks: `` `@README` ``.
- **Path-scoped rules** in `.claude/rules/*.md` with a `paths:` frontmatter glob load **only** when Claude touches matching files — that's how you keep per-area detail out of the always-on budget.
- **Auto memory** (v2.1.59+) is separate: Claude writes its own notes to `~/.claude/projects/<project>/memory/MEMORY.md`. You author CLAUDE.md; Claude maintains auto memory. Browse both with `/memory`.

### 🧠 Deep dive — anatomy of a SKILL.md

A skill is a **directory** whose entrypoint is `SKILL.md`:

```
.claude/skills/run-our-suite/
├── SKILL.md          # required: frontmatter + instructions
├── reference.md      # optional: loaded only when SKILL.md points to it
└── scripts/
    └── flaky-scan.sh # optional: executed, never loaded into context
```

Frontmatter fields you'll actually use (all optional; only `description` is recommended):

| Field | What it does |
|---|---|
| `name` | Display label in listings. Defaults to the directory name. The **command** you type comes from the directory name, not this. |
| `description` | What it does **and when to use it**. This is what Claude matches on to auto-trigger. Put the key use case first; combined `description`+`when_to_use` is capped at 1,536 chars. |
| `disable-model-invocation: true` | Only *you* can run it (`/name`). Use for side-effecty things — deploy, commit, open-PR — so Claude can't decide to fire them. |
| `user-invocable: false` | Only *Claude* can run it. Use for background knowledge that isn't a user action. |
| `allowed-tools` | Pre-approve tools while the skill is active, e.g. `Bash(git add *) Bash(git commit *)`. Takes effect after you trust the workspace. |
| `argument-hint` | Autocomplete hint, e.g. `[issue-number]`. |

Body mechanics:
- **Dynamic context injection:** a line starting with `` !`<command>` `` runs *before* Claude sees the skill, and its output is inlined. So `` !`git diff HEAD` `` ships the live diff into the prompt. Multi-line: a fenced ` ```! ` block.
- **Arguments:** `$ARGUMENTS` (all), `$0`/`$1` (positional), `${CLAUDE_SKILL_DIR}` (the skill's own dir — use it to call bundled scripts portably).
- **Lifecycle:** once invoked, the rendered body stays in context for the rest of the session; it is **not** re-read each turn. Write standing instructions, not one-time narration. Keep the body tight (under ~500 lines).
- **Portability:** SKILL.md follows the open **Agent Skills** standard ([agentskills.io](https://agentskills.io)) — the same folder works across Claude Code, and other compliant agents. Claude Code adds extras (invocation control, `context: fork`).

### 🎥 DEMO — a tight CLAUDE.md + a real "run-our-suite" skill

Scenario: a Python service, `pytest` + Playwright, PRs against `develop`. We'll give Claude the facts (CLAUDE.md) and one repeatable procedure (a skill).

**1. Seed the project CLAUDE.md.** From the repo root, let Claude draft it from what it discovers:

```bash
claude
> /init
```

`/init` analyzes the codebase and writes a starting `CLAUDE.md` (build/test commands, conventions). If one exists, it *suggests* improvements instead of overwriting.

**2. Prune it to a tight, specific file.** Open `./.claude/CLAUDE.md` (or `./CLAUDE.md`) and replace fluff with verifiable facts:

```markdown
# Payments Service — Agent Context

## Stack
- Python 3.12, FastAPI. Package mgmt: `uv`. NOT npm/poetry.
- Tests: `pytest`. E2E: Playwright (Python).

## Commands (use these exactly)
- Unit tests:  `uv run pytest -m "not slow"`
- Full suite:  `uv run pytest`
- Lint:        `uv run ruff check .`  (run before every commit)

## Conventions
- API handlers live in `src/payments/api/`.
- Use 4-space indent. Type hints required on public functions.

## Off-limits (do not edit without asking)
- `tests/fixtures/golden/`  — regenerate only via `scripts/regen_golden.py`
- `migrations/`             — generated by Alembic

## Workflow
- PRs target `develop`, never `main`.
```

Notes: ~20 lines, every rule concrete and checkable ("`uv run pytest`," not "test the code"). This is the whole point — short and specific beats long and vague.

**3. Verify it's actually loaded:**

```bash
> /memory
```

`/memory` lists every CLAUDE.md / CLAUDE.local.md / rules file in the current session. If your file isn't listed, Claude can't see it.

**4. Author the skill.** The `/init` interactive flow (set `CLAUDE_CODE_NEW_INIT=1`) can scaffold skills, or just create the folder and file directly:

```bash
mkdir -p .claude/skills/run-our-suite
```

Save this to `.claude/skills/run-our-suite/SKILL.md`:

````markdown
---
name: run-our-suite
description: Run this project's test suite the correct way and triage failures. Use when the user asks to run tests, check if tests pass, or before opening a PR.
allowed-tools: Bash(uv run pytest *) Bash(uv run ruff *)
---

# Run our test suite

## Current state
- Branch: !`git branch --show-current`
- Changed files: !`git diff --name-only HEAD`

## Steps
1. Run lint first: `uv run ruff check .`. If it fails, fix lint before tests.
2. Run fast tests: `uv run pytest -m "not slow"`.
3. If a test fails: show the failing test name + assertion. Do NOT edit
   anything under `tests/fixtures/golden/` to make a test pass — that is a
   real regression, report it instead.
4. If fast tests pass and the user asked for a full check, run `uv run pytest`.
5. End with a one-line verdict: PASS or FAIL (n failures).
````

Why these choices: the `description` names the trigger phrases ("run tests," "before a PR") so Claude auto-loads it; `allowed-tools` means no permission prompt on the two commands it actually runs; the `` !`git ...` `` lines inline live repo state; step 3 encodes the off-limits rule *at the moment it matters*.

**5. Invoke it two ways.** Directly:

```bash
> /run-our-suite
```

Or let the description trigger it — no slash:

```bash
> can you check the tests pass before I push?
```

Both render the same body with the live branch/diff already inlined. Claude lints, runs the right `pytest` invocation, and returns `PASS`/`FAIL`.

**6. (Bonus) a controlled side-effect skill — "open-a-pr-our-way":**

````markdown
---
name: open-a-pr-our-way
description: Open a pull request following our conventions (base develop, our template).
disable-model-invocation: true
allowed-tools: Bash(gh pr create *) Bash(git push *)
---

# Open a PR our way

Open a PR for the current branch:
1. Push the branch: `git push -u origin HEAD`.
2. Create the PR against **develop** (never main):
   `gh pr create --base develop --fill`
3. Report the PR URL.
````

`disable-model-invocation: true` is deliberate: opening a PR is a side effect — *you* decide when, via `/open-a-pr-our-way`, and Claude never fires it on its own.

### 🧪 LAB 3.1 — Ship one project skill + a CLAUDE.md (45 min)

Deliverable, committed to a real repo of yours:

1. **CLAUDE.md.** Run `/init`, then prune to a tight `./.claude/CLAUDE.md` (target < 200 lines, aim for ~30): stack, exact test/lint commands, at least one *off-limits* directory, and one workflow rule. Every line must be concrete enough to verify.
2. **A project skill** at `.claude/skills/<name>/SKILL.md` that encodes one repeatable workflow you actually do (e.g. `run-our-suite`, `open-a-pr-our-way`, or `update-changelog`). It must have: a `description` with real trigger phrases, at least one `` !`command` `` dynamic-context line, and an `allowed-tools` entry.
3. **Invoke it both ways:** once with `/<name>`, and once by phrasing a request that matches the description (no slash) so Claude auto-triggers it. Confirm the body loaded via the run.
4. **Verify loading:** run `/memory` and confirm your CLAUDE.md is listed.
5. **Commit** `.claude/CLAUDE.md` and `.claude/skills/<name>/` to version control with a message like `chore: agent memory + run-our-suite skill`.

Acceptance: a teammate cloning the repo and running `claude` gets your conventions for free and can type `/<name>` to run your workflow — zero re-explaining.

### 🧪 LAB 3.2 — Personal meta-rule (10 min, optional)

Add one cross-project rule to `~/.claude/CLAUDE.md` (e.g. `- Never push or open a PR without explicit approval.`). Open Claude in a *different* repo, run `/memory`, and confirm the user-scope file is listed there too. This is the "follows you everywhere" half of the hierarchy.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Dumping a 600-line CLAUDE.md | Claude ignores half of it; sessions feel sluggish | Cut to < 200 lines of *facts*; move procedures to skills, per-area detail to `.claude/rules/` with `paths:` |
| Vague `description` on a skill | `/skill` works but Claude never auto-triggers it | Front-load real trigger phrases ("run tests," "before a PR"); it's a retrieval problem |
| Procedure stuffed into CLAUDE.md | Always-loaded numbered checklist burns tokens every session | Move it to a `SKILL.md` — body loads only on invoke |
| Side-effect skill auto-fires | Claude deploys/PRs on its own when code "looks done" | Add `disable-model-invocation: true` |
| Expecting CLAUDE.md to *block* edits | Claude still edits an "off-limits" dir | CLAUDE.md is context, not enforcement — use a `PreToolUse` hook for hard blocks |
| Assuming `@import` saves tokens | Context still full despite splitting files | Imports load at launch too; only `paths:`-scoped rules or skills defer loading |

### ❓ Quiz

1. A fact that is true in every session vs. a five-step procedure you run occasionally — which goes in CLAUDE.md and which becomes a Skill, and why? *(Fact → CLAUDE.md, because it must always be in context; procedure → Skill, because progressive disclosure loads the body only when invoked, so it costs ~0 tokens until needed.)*
2. What is the single recommended (and effectively required-for-triggering) frontmatter field in `SKILL.md`, and what does Claude use it for? *(`description` — Claude matches it to decide when to auto-load the skill.)*
3. You write `@docs/runbook.md` in CLAUDE.md to "save context." Does it? *(No — imports still load in full at launch; they help organization, not token cost. Use `paths:`-scoped rules or a skill to defer loading.)*
4. Where does a *project* skill live vs. a *personal* one, and who can use each? *(`.claude/skills/<name>/SKILL.md` = this project, shared via git; `~/.claude/skills/<name>/SKILL.md` = all your projects, just you.)*
5. Your skill must run `pytest` without a permission prompt every time, but you don't want Claude firing it autonomously. Which two frontmatter fields? *(`allowed-tools: Bash(uv run pytest *)` to pre-approve, plus `disable-model-invocation: true` to keep invocation manual.)*

### ✅ Checkpoint

**Module 3 complete when:** your repo contains a committed `.claude/CLAUDE.md` (< 200 lines, concrete commands + an off-limits dir) **and** a working `.claude/skills/<name>/SKILL.md`, you have invoked that skill **both** via `/<name>` and via a natural-language request that auto-triggered it, and `/memory` lists your CLAUDE.md as loaded.

---

## Module 4 — Subagents & Orchestration — Parallelism Without Context Collapse (~3.5h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

You ask Claude to "audit these 12 service modules for missing error handling." It opens file 1, reads 400 lines. File 2, 380 lines. By file 7 the context window is 60% full of source you'll never look at again, the model starts forgetting what the *task* was, and the summary it finally gives you is mush — it compacted away the findings from files 1–4 to make room for files 8–12.

That's **context collapse**, and it's the single biggest reason long agent runs degrade. The fix isn't a bigger context window. It's the same instinct you already have from test automation: don't run 12 suites serially in one process — **fan them out**. Twelve subagents, each reading one slice in its *own* context window, each returning a three-line summary. Your main thread stays clean and never sees a single line of source. Wall-clock time drops because they run in parallel. And this exact pattern is how you'll run **N eval tasks × M arms** in Phase 5 without one giant run melting down.

### 🧠 The 60-second answer

A **subagent** is a fresh Claude instance spawned by the main agent via the **Agent tool** (renamed from `Task` in v2.1.63 — `Task(...)` still works as an alias). It gets its **own context window**, its **own tool permissions**, and can run on a **cheaper/faster model**. It does verbose work in isolation and returns only a summary.

```
            MAIN THREAD  (your clean context)
                  │  spawns via Agent tool
      ┌───────────┼───────────┬───────────┐
      ▼           ▼           ▼           ▼
  subagent A  subagent B  subagent C  subagent D     ← parallel, isolated
  (Haiku)     (Haiku)     (Sonnet)    (Haiku)         ← per-agent model
  reads svc/  reads api/  edits auth/ reads db/
      │           │           │           │
      └──────► returns only summaries ◄────┘          ← main thread never
                                                        sees the raw output
```

| Concept | What it is | Where it lives |
|---|---|---|
| Built-in subagents | `Explore` (Haiku, read-only), `Plan`, `general-purpose` | ship with Claude Code |
| Custom subagent | Markdown + YAML you define | `.claude/agents/<name>.md` (project) or `~/.claude/agents/<name>.md` (user) |
| Spawn mechanism | The **Agent** tool (alias `Task`) | invoked automatically or on request |
| Isolation knob | `isolation: worktree` → own git checkout | frontmatter field |
| Parallel sessions | `claude --worktree <name>` | separate terminal, separate branch |

### 💡 Why this makes you faster (and a better agent tester)

| Feature | Productivity payoff vs naive prompting | Pays off when TESTING agents (Phases 4–7) |
|---|---|---|
| Own context window per subagent | Reads/logs/diffs stay out of your main thread — no collapse, no premature compaction | Each eval task runs in a clean window; one arm's noise can't pollute another's transcript |
| Parallel fan-out | 12 files analyzed concurrently, not serially — wall-clock collapses | Run N tasks × M arms (prompts/models/tools) simultaneously in Phase 5 harnesses |
| Per-agent model routing | Route Haiku for scan/research, Sonnet/Opus for the hard edit — pay for capability only where it's needed | Cost control on large eval sweeps; cheap models for grading scaffolds, capable models for the system-under-test |
| Tool restriction (`tools` / `disallowedTools`) | A research agent that *physically cannot* write is a safer scanner | This IS how you sandbox an agent-under-test: pin its exact tool surface and assert it stays in bounds |
| `isolation: worktree` + `--worktree` | Parallel edits don't clobber each other's files | Parallel eval arms editing the same repo get isolated checkouts — no cross-contamination of results |

The Selenium bridge: you already know not to point 10 WebDriver sessions at the same browser profile. Subagents are the same discipline — isolated workers, a shared coordinator, results merged at the end. You're not learning a new idea, you're applying an old one to agents.

### 🧠 Deep dive — the custom subagent file

A custom subagent is a Markdown file: **YAML frontmatter** (config) + **body** (the system prompt). Only `name` and `description` are required.

```markdown
---
name: code-reviewer
description: Expert code review specialist. Use proactively after writing or modifying code.
tools: Read, Grep, Glob, Bash
model: sonnet
color: cyan
---

You are a senior code reviewer ensuring high standards of quality and security.

When invoked:
1. Run `git diff` to see recent changes
2. Focus on modified files only
3. Begin review immediately

Provide feedback by priority: Critical (must fix) / Warning (should fix) / Suggestion.
Include a concrete fix for each issue.
```

Frontmatter fields you'll actually use:

| Field | Required | Notes |
|---|---|---|
| `name` | ✅ | lowercase + hyphens; identity comes from this, **not** the filename |
| `description` | ✅ | Claude reads this to decide when to delegate. Add "use proactively" to encourage it |
| `tools` | — | allowlist, e.g. `Read, Grep, Glob, Bash`. Omit to inherit everything |
| `disallowedTools` | — | denylist, e.g. `Write, Edit` — keep everything else |
| `model` | — | `haiku` \| `sonnet` \| `opus` \| `fable` \| full ID (`claude-opus-4-8`) \| `inherit`. Defaults to `inherit` |
| `isolation` | — | `worktree` → subagent gets its own git checkout (branched from your default branch) |
| `permissionMode` | — | `default` \| `acceptEdits` \| `plan` \| `dontAsk` \| `bypassPermissions` \| `auto` |
| `memory` | — | `project` \| `user` \| `local` → persistent learnings across sessions |
| `background` | — | `true` → always runs concurrently |
| `color` | — | UI tint in the task list: `red`/`blue`/`green`/`yellow`/`purple`/`orange`/`pink`/`cyan` |

> Subagent files are **loaded at session start**. If you hand-edit one on disk, restart Claude Code (or use `/agents`, which takes effect immediately).

### 🧠 Deep dive — model routing for cost

Resolution order when a subagent runs (first match wins):

1. `CLAUDE_CODE_SUBAGENT_MODEL` env var
2. per-invocation `model` parameter Claude passes
3. the subagent's `model` frontmatter
4. the main conversation's model

Practical routing rule for eval work:

```
scan / search / "where is X" / read-only research   → haiku   (fast, cheap)
synthesize findings / write the report               → sonnet
hard multi-file refactor / the system-under-test     → opus / inherit
```

The built-in **Explore** agent already does this for you — it's Haiku + read-only by design, which is why "use a subagent to find…" is cheap.

### 🎥 DEMO — fan-out research + a custom code-reviewer

**1. Fan-out: parallel research subagents (no setup needed).** In any repo, just ask for parallel investigation. Claude spawns multiple subagents via the Agent tool:

```text
Research how auth, the database layer, and the API routing each handle
errors — use a separate subagent for each, in parallel, and report only
each module's error-handling summary.
```

Watch the subagent panel below the prompt: three rows spin up concurrently. Each reads its slice in an isolated window; your main thread receives three tidy summaries, not 1,200 lines of source.

**2. Create a custom subagent the guided way:**

```text
/agents
```

Switch to the **Library** tab → **Create new agent** → choose **Project** (saves to `.claude/agents/`) → **Generate with Claude**, describe it, pick **Read-only tools**, pick a model, save. It's usable immediately.

**3. Or write the file by hand.** Create `.claude/agents/test-auditor.md`:

```markdown
---
name: test-auditor
description: Scans a test suite for weak assertions, missing edge cases, and flaky patterns. Use proactively when reviewing tests. Read-only.
tools: Read, Grep, Glob
model: haiku
color: yellow
---

You are a test-automation auditor (think Selenium/pytest reviewer).

When invoked:
1. Glob the test files in the path you're given
2. Flag: assertions that only check "no exception", hardcoded sleeps,
   shared mutable state between tests, missing negative/edge cases
3. Return a table: file | line | issue | suggested fix

Do NOT modify any files. Report only.
```

Restart the session (file was added on disk), then invoke it explicitly with an @-mention so Claude *must* use it:

```text
@agent-test-auditor audit everything under tests/
```

**4. Inspect the run.** Open `/agents` → **Running** tab to see it live. Transcripts persist at `~/.claude/projects/{project}/{sessionId}/subagents/agent-{id}.jsonl` if you want to read exactly what the subagent did.

**5. Parallel sessions with worktrees (no file collisions).** For two genuinely concurrent workstreams on the same repo, give each its own checkout:

```bash
# terminal 1
claude --worktree feature-auth
# terminal 2 (different branch, isolated files)
claude --worktree fix-flaky-tests
```

Each `--worktree` is a separate git checkout on its own branch, so parallel edits never collide. (For a *single* subagent that needs an isolated checkout, set `isolation: worktree` in its frontmatter instead.)

### 🧠 Deep dive — delegation judgment: designing for failure & the reviewer gate

Spawning sub-agents is easy. Knowing *what* to hand off — and defending against how it will go wrong — is the actual skill. Two habits separate a Level-2/3 operator from someone who just fans out prompts and hopes.

**1. Design for failure before you delegate.** Before you kick off an agent and walk away, ask the tester's question: *where will this trip?* Then remove the trip hazards up front:

- **Kill ambiguity.** Any decision you leave undefined, the agent will guess — and guess consistently wrong on *your* conventions. Pin the files, the patterns, and the acceptance criteria in the prompt (or in `CLAUDE.md`).
- **Turn risky parts into a target, not a hope.** For the part most likely to break, *write the failing test first* and hand it to the agent as the definition of done. This is the automation engineer's instinct applied to delegation: the agent isn't done when it *says* so — it's done when your test is green.
- **Triage: fire-and-forget vs. stay-nearby.** If you've genuinely removed the gotchas (clear scope, low blast radius, cheap to verify), delegate and go to a meeting. If you *can't* de-risk it — ambiguous design, high blast radius, no cheap verification — don't pretend you can walk away; stay in the loop and review incrementally. Misjudging this is the #1 cause of "the agent confidently did the wrong thing for an hour."

**2. Add a reviewer sub-agent as a quality gate.** Give one sub-agent a strict "principal engineer / design reviewer" role — security, edge cases, repo conventions, missing tests — and route every change through it *before* it reaches your eyes. It's a pure productivity move: the reviewer burns cheap tokens catching the obvious stuff so you spend your expensive attention only on what survives.

```text
---
name: design-reviewer
description: Strict senior reviewer. Invoke on every diff before human review.
tools: Read, Grep, Glob
---
You are a skeptical principal engineer. Review the diff for: security holes,
unhandled edge cases, violations of this repo's conventions, and missing tests.
Do NOT edit files. Return a table: severity | file:line | issue | required fix.
Approve only if you'd stake your name on it.
```

Notice this is the *same pattern* you'll meet again in Phase 7 as a **judge agent** — here it guards your PRs as a productivity tool; there it becomes an evaluation instrument you'll have to *prove is reliable*. Wielding it now is what makes measuring it later concrete.

### 🧪 LAB 4.1 — Build and run a custom subagent (35 min)

**Deliverable:** a committed `.claude/agents/<name>.md` plus a short notes file proving you observed isolation/parallelism.

1. Pick a real repo you own (or your bootcamp repo).
2. Author `.claude/agents/code-reviewer.md` with: a restricted toolset (`tools: Read, Grep, Glob, Bash` — **no Write/Edit**), `model: sonnet`, a `color`, and a focused review-checklist system prompt.
3. Make a small change to the repo (introduce one obvious smell — a bare `except`, a magic number, whatever).
4. Restart Claude Code, then run: `@agent-code-reviewer look at my recent changes`.
5. Confirm two things and write them in `tasks/m04-notes.md`:
   - The reviewer **could not** edit files (proof the `tools` allowlist held).
   - In `/agents` you can see the run, and the main thread received a *summary*, not the raw `git diff`.
6. `git add .claude/agents/code-reviewer.md tasks/m04-notes.md && git commit -m "Module 4: custom code-reviewer subagent"`.

### 🧪 LAB 4.2 — Fan-out with model routing (25 min)

**Deliverable:** a one-paragraph reflection in `tasks/m04-notes.md`.

1. In the same repo, prompt: *"Using separate subagents in parallel, summarize the responsibilities of each top-level source directory — route the scanning to fast/cheap models."*
2. Watch the subagent panel: note how many ran concurrently and which model each used.
3. Record: did the main context stay clean (small token growth) vs. what you'd expect if you'd read all those files inline? This is the exact muscle you'll use to fan out eval tasks in Phase 5.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Edited the agent file but it didn't change behavior | Old prompt/tools still in effect | Subagents load at **session start** — restart, or edit via `/agents` (live) |
| Vague `description` | Claude never auto-delegates to your agent | Make it specific + add "use proactively"; or force it with `@agent-<name>` |
| Forgot to restrict tools on a "reviewer" | Read-only agent silently edits files | Set `tools:` to an allowlist *or* `disallowedTools: Write, Edit` |
| Spawning 15 subagents that each return huge results | Main context fills anyway — collapse just moved | Have each return a **summary**, not raw dumps; for sustained parallelism use agent teams |
| Two parallel agents editing the same files | Merge garbage, clobbered changes | `isolation: worktree` per-agent, or `claude --worktree <name>` per session |

### ❓ Quiz

1. Where does a **project-scoped** custom subagent file live, and which two frontmatter fields are required? *(`.claude/agents/<name>.md`; `name` and `description`.)*
2. You want a research subagent that is physically incapable of modifying the repo. Name two ways to enforce that in frontmatter. *(`tools: Read, Grep, Glob` as an allowlist, **or** `disallowedTools: Write, Edit` as a denylist.)*
3. What does `model: inherit` do, and what is the default if you omit `model` entirely? *(Uses the main conversation's model; `inherit` is also the default when omitted.)*
4. Two parallel agents need to edit the same files without colliding. What's the isolation mechanism? *(A git worktree — `isolation: worktree` in frontmatter, or `claude --worktree <name>` for a whole session.)*
5. Why does fan-out research protect your main context window? *(Each subagent reads its slice in its own isolated context and returns only a summary — the raw file contents/logs never enter the main thread.)*

### ✅ Checkpoint

**Module 4 complete when:** you've committed a working `.claude/agents/<name>.md` to a repo, invoked it via `@agent-<name>`, confirmed its tool restriction held (it could not write when configured read-only), and observed at least two subagents running in parallel in the `/agents` Running tab.

---

## Module 5 — MCP for Power Users — One Server, Every Tool (~4h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

You spent three days in 2019 writing a Jira "integration" for your Selenium suite: a brittle REST wrapper, hardcoded auth, a custom JSON parser. Then the team adopted a second test runner and you wrote the *whole thing again* in a different language. That's the N×M problem — **N tools × M clients = N×M bespoke integrations**, every one a maintenance liability.

MCP (Model Context Protocol) kills it. Build a server **once**, and *every* compliant client — Claude Code, Codex, Cursor, Gemini CLI, Copilot — speaks to it without a line of glue. In December 2025 the protocol was donated to the Linux Foundation, so it's a real open standard now, not a vendor toy. By the end of this module you'll connect an existing server and ship your own one-tool server in about 40 lines of Python.

### 🧠 The 60-second answer

MCP is a client/server protocol. Your agent (the **client/host**) talks to **servers** that expose three primitives:

| Primitive | What it is | Selenium analogy | Phase you'll test it in |
|---|---|---|---|
| **Tools** | Actions the model can *call* (side effects) | Page Object methods (`login()`, `addToCart()`) | Phase 4 — tool contracts |
| **Resources** | Read-only context the model can *load* | Test fixtures / seed data | Phase 4 — context fidelity |
| **Prompts** | Reusable templates the user invokes | Parametrized test templates | Phase 7 — eval scaffolds |

Two transports:

```
stdio  ── local process, launched by the client (a CLI you run)   → fast, private, no network
http   ── remote URL, OAuth-capable (streamable-http)             → SaaS, teams, push events
```

N×M → **N+M**: each server written once, each client written once. That's the whole pitch.

### 💡 Why this makes you faster (and a better agent tester)

| MCP feature | Productivity payoff (vs naive prompting) | Pays off when you TEST agents (Phases 4–7) |
|---|---|---|
| **One server, every client** | Stop pasting Jira/Sentry/DB output into chat — the agent reads it directly | One server = one contract surface to test, reused across every harness you build |
| **Tools are machine-readable contracts** | Typed inputs/outputs the model can't fat-finger | Phase 4: you'll assert tool *schemas* and *return shapes* like API contracts |
| **Resources separate data from action** | Load 50 files of context without 50 tool calls | Phase 4: verify the agent grounds on the *right* resource, not stale context |
| **Prompts are versioned templates** | Repeatable workflows instead of re-typed instructions | Phase 7: prompts become fixtures in your eval suite |
| **Servers are sandboxed external code** | Reuse community servers safely-ish | Phase 6: tool **poisoning** — a malicious server description that hijacks the agent — is a real attack you'll learn to detect |

The mindset shift from Selenium: you stop testing *a UI a human clicks* and start testing *a contract a model calls*. MCP is where that contract lives.

### 🧠 Deep dive — where config lives and which scope wins

`claude mcp add` writes to one of three scopes. Pick deliberately:

| Scope | Flag | Stored in | Shared? | Use for |
|---|---|---|---|---|
| **local** (default) | `--scope local` | `~/.claude.json` (under this project's path) | No — private to you, this project only | Personal/experimental servers, creds you don't want committed |
| **project** | `--scope project` | `.mcp.json` at repo root | Yes — checked into git | Team servers everyone on the repo should get |
| **user** | `--scope user` | `~/.claude.json` (user-wide) | No — but available in all your projects | Servers you want everywhere (e.g. your notes server) |

A **project-scoped** `.mcp.json` is the team artifact. Claude Code prompts for approval before loading project servers from a repo you cloned (a security gate — see Phase 6). Reset those approvals with `claude mcp reset-project-choices`.

Minimal `.mcp.json` (project root) for a local stdio server and a remote http server:

```json
{
  "mcpServers": {
    "repo-stats": {
      "command": "uv",
      "args": ["run", "--directory", "${CLAUDE_PROJECT_DIR}/mcp/repo-stats", "repo_stats.py"]
    },
    "sentry": {
      "type": "http",
      "url": "https://mcp.sentry.dev/mcp"
    }
  }
}
```

Note `${CLAUDE_PROJECT_DIR}` — Claude Code expands env vars in `.mcp.json` so teammates on different machines still resolve paths. The `type` field accepts `http` (alias for the spec's `streamable-http`), `sse`, `stdio`, or `ws`.

### 🎥 DEMO — connect one server, then scaffold your own

**Part A — add an existing remote server (60 seconds)**

1. Add Sentry over HTTP, local scope (default):

   ```bash
   claude mcp add --transport http sentry https://mcp.sentry.dev/mcp
   ```

2. Confirm it registered and inspect it:

   ```bash
   claude mcp list
   claude mcp get sentry
   ```

3. Inside Claude Code, open the panel and finish any OAuth/login:

   ```
   /mcp
   ```

   The `/mcp` panel shows a tool count next to each server. A server advertising the tools capability but exposing **zero** tools is flagged — your first contract smell (Phase 4).

4. A server needing a static token uses `--header`:

   ```bash
   claude mcp add --transport http secure-api https://api.example.com/mcp \
     --header "Authorization: Bearer your-token"
   ```

5. Remove it when done:

   ```bash
   claude mcp remove sentry
   ```

**Part B — scaffold and connect a 1-tool stdio server with the Python SDK**

1. Create the project (the official quickstart uses `uv`):

   ```bash
   mkdir -p mcp/repo-stats && cd mcp/repo-stats
   uv init .
   uv add "mcp[cli]"
   ```

2. Write the server — `mcp/repo-stats/repo_stats.py`:

   ```python
   from pathlib import Path
   from mcp.server.fastmcp import FastMCP

   mcp = FastMCP("repo-stats")

   @mcp.tool()
   def repo_stats(path: str = ".") -> dict:
       """Return file count, total lines, and largest file for a repo directory.

       Args:
           path: Directory to analyze. Defaults to the current directory.
       """
       root = Path(path)
       files = [p for p in root.rglob("*.py") if ".git" not in p.parts]
       lines = {p: sum(1 for _ in p.open(encoding="utf-8", errors="ignore")) for p in files}
       total = sum(lines.values())
       largest = max(lines, key=lines.get).name if lines else None
       return {"py_files": len(files), "total_lines": total, "largest_file": largest}

   if __name__ == "__main__":
       mcp.run(transport="stdio")
   ```

   FastMCP turns the **type hints** (`path: str`) and the **docstring** into the tool's machine-readable schema automatically. That schema *is* the contract you'll test in Phase 4 — write the docstring like a spec, not a comment.

3. Smoke-test it in isolation with the **MCP Inspector** *before* wiring it to any agent:

   ```bash
   npx @modelcontextprotocol/inspector uv run repo_stats.py
   ```

   The Inspector is a browser UI that lists your tools, lets you call `repo_stats` by hand, and shows the raw request/response. This is the agent-tester's equivalent of hitting an endpoint in Postman before writing the Selenium test — verify the contract, *then* automate.

4. Register it with Claude Code as a project-scoped stdio server (the `--` separates Claude's flags from the command it should launch):

   ```bash
   claude mcp add --transport stdio repo-stats --scope project \
     -- uv run --directory ./mcp/repo-stats repo_stats.py
   ```

5. Verify, then call it from inside Claude Code:

   ```bash
   claude mcp get repo-stats
   ```
   ```
   /mcp
   > Use the repo_stats tool to summarize this repository.
   ```

   You should see the agent invoke `repo-stats:repo_stats` and return `{py_files, total_lines, largest_file}`. You just shipped a tool every MCP client on earth can now call.

### 🧪 LAB 5.1 — build and connect your own 1-tool server (45 min)

**Deliverable:** a working stdio MCP server committed to your bootcamp repo, plus the `.mcp.json` that connects it.

1. Under `mcp/<your-tool>/`, build a one-tool server with the Python SDK (or TS SDK if you prefer). Pick a tool with a *real, checkable* return shape. Suggestions:
   - `repo_stats` (as in the demo), **or**
   - `jira_lookup(ticket_id: str) -> dict` returning a **mocked** ticket `{"id", "title", "status", "assignee"}` from a hardcoded dict — no real Jira needed.
2. Write the docstring as a contract: state every arg and the exact return keys.
3. Verify in **MCP Inspector** (`npx @modelcontextprotocol/inspector ...`). Call the tool with a valid and an invalid input; note both responses.
4. Connect it **project-scoped** so it lands in `.mcp.json`:
   ```bash
   claude mcp add --transport stdio <your-tool> --scope project -- <run command>
   ```
5. From Claude Code, prompt the agent to call your tool and paste the transcript into `mcp/<your-tool>/RUN.md`.
6. Commit `repo_stats.py` (or your server), `.mcp.json`, and `RUN.md`.

**Done when:** a teammate could `git clone`, run `claude`, approve the project server, and call your tool with zero extra setup.

### 🧪 LAB 5.2 — contract notes for Phase 4 (15 min, optional)

In `mcp/<your-tool>/CONTRACT.md`, write down — as if for a future test suite — (a) the exact tool name the agent sees, (b) the input schema, (c) the guaranteed output keys and types, (d) one input that *should* fail and how. This file becomes your starting fixture when you write tool-contract tests in Phase 4.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Missing `--` before the stdio command | `claude mcp add` treats `uv`/`npx` args as its own flags and errors | Always separate: `claude mcp add --transport stdio name -- <cmd> <args>` |
| Printing to **stdout** in a stdio server | Server connects then silently breaks; garbled JSON-RPC | stdio uses stdout for the protocol — log to **stderr** only (`print(..., file=sys.stderr)`) |
| No docstring / no type hints on the tool | Tool appears but the model misuses it or it shows zero params | FastMCP builds the schema from hints + docstring — write both |
| Expecting a cloned `.mcp.json` to "just work" | Project server stuck as `⏸ Pending approval` in `/mcp` | Run `claude` interactively and approve; reset with `claude mcp reset-project-choices` |
| Putting secrets directly in committed `.mcp.json` | API key leaks into git | Use `${ENV_VAR}` expansion or `--scope local` (stored in `~/.claude.json`, not the repo) |

### ❓ Quiz

1. MCP turns an N×M integration problem into what, and why does that matter for a tester? *(N+M — write each server once and each client once; for a tester it means one contract surface to test, reused by every harness.)*
2. Name the three MCP primitives and which is the only one with side effects. *(Tools, Resources, Prompts; only **Tools** perform actions/side effects.)*
3. When do you use the `stdio` transport vs `http`? *(stdio = local process the client launches — fast, private, no network; http = remote URL, OAuth-capable, can push events — for SaaS/team servers.)*
4. Which scope writes to `.mcp.json` at the repo root and is meant to be committed? *(`--scope project`.)*
5. In FastMCP, where does the tool's machine-readable schema come from? *(From the function's type hints and docstring.)*

### ✅ Checkpoint

**Module 5 complete when:** running `claude mcp get <your-tool>` shows your server connected, and from inside a Claude Code session the agent successfully calls your one tool and returns its structured result — with `mcp/<your-tool>/` (server + `.mcp.json` + `RUN.md`) committed to your repo.

---

## Module 6 — Hooks & Deterministic Automation — The Last 10% (~3h)

> 🎥 *Video module — recommended length: 20 min*

### 🪝 The hook

You spent Module 4 writing a beautiful `CLAUDE.md`: "ALWAYS run `prettier` before you finish." For three sessions it worked. On the fourth — a long refactor, context window 80% full — the model edited nine files, declared victory, and stopped. No prettier. The diff hit CI with mixed quotes and a 41-character line and your team lead's review comment: *"did you even run the formatter?"*

Here's the thing every test automation engineer already knows in their bones: **an instruction that the system MAY follow is not a gate. A gate is something that ALWAYS runs.** Your pre-commit hook doesn't ask your feelings about lint — it runs `eslint`, and if it's red, your commit dies. That determinism is the entire reason you trust it.

`CLAUDE.md` is advisory. Hooks are deterministic. This module is about moving your quality bar from "the model usually remembers" to "the shell ALWAYS executes." It's the last 10% — and it's the 10% that makes the agent loop trustworthy.

### 🧠 The 60-second answer

A **hook** is a shell command Claude Code runs *for you* at a lifecycle event. You declare it in `settings.json`; the harness — not the model — executes it. The model cannot forget, skip, or "decide" not to run it.

```
CLAUDE.md instruction   →  model MAY comply   →  probabilistic  ✗ not a gate
Hook in settings.json   →  harness ALWAYS runs →  deterministic  ✓ a gate
```

```
            Claude Code agent loop
  ┌──────────────────────────────────────────────┐
  │ SessionStart → [prompt] → PreToolUse → TOOL   │
  │                              ↑ can BLOCK       │
  │            TOOL runs → PostToolUse → [continue]│
  │                              ↑ lint/format     │
  │   model wants to finish → Stop                 │
  │                              ↑ run tests; exit 2 = "no, keep going" │
  └──────────────────────────────────────────────┘
```

The events you'll use 90% of the time:

| Event | Fires when | Classic use |
|---|---|---|
| `PreToolUse` | before a tool runs | block dangerous `Bash(rm *)`, deny edits to `.env` |
| `PostToolUse` | after a tool succeeds | format/lint every `Edit`/`Write` |
| `Stop` | model tries to end its turn | run the test suite; refuse to stop if red |
| `SessionStart` | session begins | inject git status / current branch into context |

The control lever is the **exit code**: `exit 0` = fine, **`exit 2` = blocking error** (stderr is fed back to the model so it fixes the problem).

### 💡 Why this makes you faster (and a better agent tester)

| Feature | Productivity payoff vs naive prompting | Pays off when TESTING agents (Phases 4–7) |
|---|---|---|
| `PostToolUse` format/lint | Never hand-fix style again; never re-prompt "run prettier." Every edit lands clean. | This is an **automated assertion on every action** — the harness equivalent of a per-step invariant check. |
| `Stop` runs tests | The session physically cannot end red. The "did it actually work?" loop closes itself. | A **terminal gate**: the agent's run is only "done" when an objective check passes — exactly how you'll score eval tasks. |
| `PreToolUse` deny rules | Guarantee the agent never touches prod creds / `rm -rf` / protected paths. | A **safety gate inside the loop** — the prototype of the guardrails you'll build into a real agent harness. |
| Exit-code contract (`exit 2`) | Deterministic, log-greppable pass/fail with no model in the loop. | Same shape as a test oracle: structured, reproducible, machine-readable verdicts. |

The Selenium bridge: you never trusted a test that *asked* the page nicely to be in the right state — you `WebDriverWait`'d on an explicit condition and failed hard if it wasn't met. Hooks are `WebDriverWait` for the agent loop. `CLAUDE.md` is a comment in the test that says "the page should be loaded by now." One is a hope; the other is an assertion.

### 🧠 Deep dive — the JSON shape (get this exactly right)

Hooks live under the `hooks` key in `settings.json`, with **three levels of nesting**: event → matcher group → handler list.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/format.sh",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

- **`matcher`** filters which tool the hook fires on. Plain letters/`|`/`,` = exact match or list: `Edit|Write` fires on either. `"*"`, `""`, or omitted = every tool. Anything with other characters is treated as a **regex**. (`Stop`, `SessionStart`, `UserPromptSubmit` take no matcher — they always fire.)
- **`type: "command"`** runs a shell command. `timeout` is in **seconds** (default 600).
- **`${CLAUDE_PROJECT_DIR}`** resolves to the repo root, so your hook scripts are portable and committable. Use it instead of absolute paths.
- Settings precedence: `.claude/settings.json` (committed, team-shared) → `.claude/settings.local.json` (gitignored, personal) → `~/.claude/settings.json` (all your projects).

### 🧠 Deep dive — the exit-code contract (the part people get wrong)

The hook talks back to the harness through its **exit code** and stdin/stderr — there is no magic.

| Exit code | Meaning | What the model sees |
|---|---|---|
| `0` | success | nothing (stdout parsed for optional JSON) |
| **`2`** | **blocking error** | stderr text, fed back as an error to act on |
| other (incl. `1`) | non-blocking error | execution continues — **`exit 1` does NOT block** |

The crucial subtlety, and the #1 thing to internalize:

- **`PreToolUse` exit 2 → blocks the tool call** before it happens. This is your hard gate.
- **`Stop` exit 2 → refuses to let the model stop**, and feeds stderr back so it keeps working. This is how "tests must pass before you finish" becomes physically enforced.
- **`PostToolUse` exit 2 → CANNOT undo the edit** (the file's already written) — but it surfaces stderr to the model, prompting an immediate fix. So PostToolUse is a *nudge*; `Stop` is the *gate*. Use both.

Your hook receives a JSON object on **stdin** describing the event — extract fields with `jq`:

```bash
tool=$(jq -r '.tool_name')              # e.g. "Edit"
file=$(jq -r '.tool_input.file_path')   # the file being edited
```

For richer control on `exit 0` you can print JSON instead — e.g. `{"decision": "block", "reason": "..."}` on `Stop`/`PostToolUse`, or a `hookSpecificOutput` with `"permissionDecision": "deny"` on `PreToolUse`. But the exit-code path covers 90% of cases and is easier to debug. Start there.

### 🎥 DEMO — a format-on-edit hook + a test gate on Stop

We'll wire two hooks into a Node/TS repo: prettier+eslint after every edit, and the test suite before the session can end.

**1. Make a hooks directory and a format script.** (Bash shown; **Windows/PowerShell variants are below** — the exit-code contract is identical, only the syntax differs.)

```bash
mkdir -p .claude/hooks
```

`.claude/hooks/format.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail

# Read the event JSON from stdin; pull out the edited file path.
file=$(jq -r '.tool_input.file_path // empty')

# Only act on source files we actually format.
case "$file" in
  *.ts|*.tsx|*.js|*.jsx|*.json|*.css|*.md) ;;
  *) exit 0 ;;   # not ours — say nothing, succeed
esac

npx prettier --write "$file"

# Lint; if it can't be auto-fixed, push the errors back to the model.
if ! npx eslint --fix "$file" 2>eslint.err; then
  echo "eslint found problems in $file that need fixing:" >&2
  cat eslint.err >&2
  rm -f eslint.err
  exit 2          # surfaces stderr to Claude so it fixes the code
fi
rm -f eslint.err
exit 0
```

```bash
chmod +x .claude/hooks/format.sh
```

**2. Write a Stop hook that runs the test suite.**

`.claude/hooks/test-gate.sh`:

```bash
#!/usr/bin/env bash
set -uo pipefail

# Run tests quietly; capture output.
if npm test --silent >test.out 2>&1; then
  rm -f test.out
  exit 0          # green — allow the session to stop
fi

echo "Test suite is RED — you cannot finish yet. Failures:" >&2
tail -n 30 test.out >&2
rm -f test.out
exit 2            # Stop + exit 2 = refuse to stop, keep fixing
```

```bash
chmod +x .claude/hooks/test-gate.sh
```

> ### 🪟 Windows / PowerShell variants
>
> The repo author is on Windows, and so are many learners — so these aren't an
> afterthought. The **exit-code contract is identical** (`exit 2` blocks, `exit 0`
> allows, stderr is surfaced to Claude); only the shell syntax changes. In
> `settings.json`, point the hook at PowerShell:
>
> ```json
> { "type": "command",
>   "command": "powershell -NoProfile -File ${CLAUDE_PROJECT_DIR}/.claude/hooks/format.ps1",
>   "timeout": 60 }
> ```
>
> `.claude/hooks/format.ps1` — note `$LASTEXITCODE` and explicit `exit`, and that the
> event JSON still arrives on **stdin**:
>
> ```powershell
> $ErrorActionPreference = 'Stop'
> $event = [Console]::In.ReadToEnd() | ConvertFrom-Json
> $file  = $event.tool_input.file_path
> if (-not $file) { exit 0 }
>
> # Only act on files we format.
> if ($file -notmatch '\.(ts|tsx|js|jsx|json|css|md)$') { exit 0 }
>
> npx prettier --write $file
>
> # Lint; if eslint can't auto-fix, push the errors back to the model with exit 2.
> $eslintOut = npx eslint --fix $file 2>&1
> if ($LASTEXITCODE -ne 0) {
>     [Console]::Error.WriteLine("eslint found problems in $file that need fixing:")
>     [Console]::Error.WriteLine($eslintOut)
>     exit 2      # exit 2 surfaces stderr to Claude — same contract as the bash version
> }
> exit 0
> ```
>
> `.claude/hooks/test-gate.ps1` (the Stop hook):
>
> ```powershell
> $testOut = npm test --silent 2>&1
> if ($LASTEXITCODE -eq 0) { exit 0 }   # green — allow stop
>
> [Console]::Error.WriteLine("Test suite is RED - you cannot finish yet. Failures:")
> [Console]::Error.WriteLine(($testOut | Select-Object -Last 30) -join "`n")
> exit 2      # Stop + exit 2 = refuse to stop, keep fixing
> ```
>
> Two Windows gotchas worth knowing, because they cost an afternoon each:
> - **`2>&1` on a native exe wraps stderr lines in error records** in PowerShell 5.1 and
>   can flip `$LASTEXITCODE` semantics — check the exit code explicitly, as above, rather
>   than trusting `$?`.
> - **No `chmod` needed** (Windows has no execute bit), but the file must be reachable and
>   PowerShell's execution policy must allow local scripts — `-File` with a full path via
>   `${CLAUDE_PROJECT_DIR}` sidesteps most policy friction. If a hook silently no-ops,
>   run the `.ps1` by hand first to see the real error.

**3. Register both in `.claude/settings.json`** (committed so the whole team gets the gate):

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/format.sh", "timeout": 60 }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          { "type": "command", "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/test-gate.sh", "timeout": 300 }
        ]
      }
    ]
  }
}
```

**4. Verify Claude Code loaded them.** Open the hooks UI inside the session:

```
/hooks
```

You should see `PostToolUse → Edit|Write` and `Stop` listed. (If you edited `settings.json` mid-session, re-running `/hooks` re-reads it.)

**5. Watch them fire.** Ask Claude to make a deliberately badly-formatted edit:

```
> add a function `add(a,b){return a+b}` to src/util.ts with ugly spacing
```

The `Edit` lands, then `PostToolUse` runs prettier (spacing fixed silently) and eslint. Now break a test on purpose and tell Claude to finish:

```
> we're done, wrap up
```

The model tries to `Stop` → `test-gate.sh` runs `npm test` → it's red → `exit 2` → the session **refuses to end** and the failing test output is handed back to the model, which goes and fixes it. You just watched a deterministic gate override the model's "I'm done."

### 🧪 LAB 6.1 — Add a deterministic quality gate to your repo (45 min)

**Deliverable:** a repo where lint/format runs on every edit and tests gate the end of every session — committed, so a teammate cloning it inherits the gates.

1. In one of your own repos (any stack — swap `prettier`/`eslint`/`npm test` for `ruff`/`pytest`, `cargo fmt`/`cargo test`, etc.), create `.claude/hooks/` with a **format hook** and a **test-gate hook** modeled on the DEMO.
2. Register them under `PostToolUse` (matcher `Edit|Write`) and `Stop` in `.claude/settings.json` using `${CLAUDE_PROJECT_DIR}` paths.
3. **Prove the format hook fires:** ask Claude to add deliberately ugly code; confirm the committed file comes out formatted without you touching it.
4. **Prove the test gate blocks:** introduce a failing test, then tell Claude to finish. Capture the moment the `Stop` hook returns `exit 2` and the session refuses to end. Paste that transcript snippet (or a screenshot) into the repo as `docs/hooks-evidence.md`.
5. Commit `.claude/settings.json`, both hook scripts, and the evidence. In your commit message, state which event each hook uses and why `Stop` (not `PostToolUse`) is the real test gate.

### 🧪 LAB 6.2 — A `PreToolUse` safety gate (optional, 20 min)

Add a `PreToolUse` hook on `matcher: "Bash"` that reads the command from stdin (`jq -r '.tool_input.command'`) and `exit 2`s if it matches `rm -rf`, `git push --force`, or touches `.env`. Echo a clear reason to stderr. Demonstrate Claude trying such a command and being **blocked before it runs**. This is your first agent-safety guardrail — you'll generalize exactly this pattern in Phase 6.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Using `exit 1` to block | Hook runs, prints error, but the action proceeds anyway | Block with **`exit 2`** — `exit 1` is a *non-blocking* error |
| Expecting `PostToolUse` to undo an edit | "It still wrote the bad file!" | The edit already happened; `PostToolUse` can only nudge. Put hard gates on `PreToolUse` (before) or `Stop` (end) |
| Wrong matcher casing / spelling | Hook never fires | Matcher is matched against `tool_name` exactly: `Edit`, `Write`, `Bash` (capital first letter); list with `Edit\|Write` |
| Absolute paths in `command` | Works on your machine, breaks for teammates / CI | Use `${CLAUDE_PROJECT_DIR}/.claude/hooks/...` |
| No `timeout` on a slow test suite | Hook killed at the 600s default mid-run | Set `timeout` (seconds) generously on `Stop` test gates |
| Hook reads args wrong | `jq` returns `null`; script no-ops silently | Inspect real stdin first: temporarily `cat >> /tmp/hook.json` to see the exact JSON shape |

### ❓ Quiz

1. Why is a hook a stronger guarantee than the same rule written in `CLAUDE.md`? *(CLAUDE.md is advisory — the model MAY follow it; a hook is executed by the harness deterministically and ALWAYS runs.)*
2. Which exit code blocks an action, and what happens to the text you print to stderr? *(`exit 2` blocks; stderr is fed back to the model as an error to act on.)*
3. You want to guarantee the test suite is green before a session ends. Which event, and why not `PostToolUse`? *(`Stop` — it fires when the model tries to end its turn and `exit 2` refuses; `PostToolUse` can't gate the end of the session and can't undo an edit that already happened.)*
4. What does `matcher: "Edit|Write"` do, and against what is it matched? *(Fires the hook for either the Edit or Write tool; it's matched against the `tool_name` field.)*
5. How does your hook script know *which file* was just edited? *(Read the event JSON from stdin and extract `.tool_input.file_path`, e.g. with `jq`.)*

### ✅ Checkpoint

**Module 6 complete when:** your repo has a committed `.claude/settings.json` with a `PostToolUse` format/lint hook and a `Stop` test-gate hook, and you have captured evidence of the `Stop` hook returning `exit 2` to **block the session from ending while a test is red** — then passing once the test is fixed.

---

## Module 7 — Headless Mode & the Agent SDK — Claude in Your Pipeline (~3.5h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

In your Selenium days, the moment that mattered wasn't running a test locally — it was the night your CI box ran the suite at 2am, with no human watching, and either went green or blocked the merge. A test that can't run unattended isn't an asset; it's a demo.

Same line in the sand for Claude. So far you've been *talking* to Claude in a terminal — a human reading, approving, nudging. That's the REPL. It's great for building. It is useless in a pipeline. You can't put "Claude opens, you eyeball the answer, you hit enter" into a GitHub Action.

This module crosses the line. One flag — `-p` — turns Claude into a **Unix process**: text in, structured result out, non-zero exit on failure, pipeable into `jq`, fail-able in CI. And when a single shell call isn't enough — when you need to drive a tool-permission decision in code, stream tokens, or build *your own* agent — the **Agent SDK** gives you the same engine as a Python/TypeScript library. This is the bridge to Phase 4 (where you'll *drive* agents in a harness) and Phase 7 (where you'll *build* one).

### 🧠 The 60-second answer

Three rungs on the same ladder, from "type and read" to "code that builds agents":

| Rung | What it is | When you reach for it | Output you get |
|---|---|---|---|
| Interactive REPL | `claude` | Building, exploring, pairing | Pretty terminal text for a human |
| **Headless / print** | `claude -p "..."` | One-shot tasks in CI, cron, build scripts, git hooks | Text, or `--output-format json` with cost/session/usage |
| **Agent SDK** | `claude_agent_sdk` (Py) / `@anthropic-ai/claude-agent-sdk` (TS) | Your own program needs the agent loop, permission callbacks, streaming, structured output | Native message objects in your process |

The mental model:

```
                 you type, you read
   REPL  ───────────────────────────────►  human in the loop

                 text in ─► result out ─► exit code
   -p    ───────────────────────────────►  pipeline citizen (jq, &&, CI)

                 import query(...)  ─► async stream of messages
   SDK   ───────────────────────────────►  you ARE the loop's owner
```

If you can write a bash one-liner, you can run Claude headless. If you can write a 30-line Python script, you can run an agent.

### 💡 Why this makes you faster (and a better agent tester)

| Capability | Productivity payoff vs naive prompting | Pays off testing agents (Phases 4–7) |
|---|---|---|
| `claude -p` returns a value | No copy/paste from a chat window — Claude becomes a step in a Makefile/CI job | Your test harness *invokes* the agent as a subprocess and asserts on stdout |
| `--output-format json` | Machine-readable `result`, `session_id`, `total_cost_usd`, `usage`, `is_error` | Eval engineering = parsing structured runs. Cost/usage is your per-run budget metric |
| Exit codes + `is_error` | A failing review *blocks the merge* automatically | Pass/fail gating is exactly what a test harness does |
| `--json-schema` structured output | Get a typed object back, not prose you regex | Deterministic assertions against `structured_output` instead of fuzzy string matching |
| Agent SDK `query()` loop | Build a reusable agent once, call it everywhere | Phase 7: the agent *you build* is an SDK program. Phase 4: you drive agents programmatically |
| Permission control in code | Lock the agent to read-only or a tool allowlist | Reproducible, sandboxed test runs — no surprise `rm -rf` in CI |

The Selenium bridge: `claude -p` is your `pytest` CLI entry point, `--output-format json` is your JUnit XML, and the Agent SDK is `webdriver` — the library you import when a one-liner isn't enough and you need to *program* the behavior.

### 🧠 Deep dive — the headless flags that actually matter

All [CLI options](https://code.claude.com/docs/en/cli-reference) work with `-p`. The ones you'll reach for constantly:

| Flag | Purpose |
|---|---|
| `-p` / `--print` | Non-interactive. Prints the result and exits. |
| `--output-format text\|json\|stream-json` | `text` (default), `json` (one object with metadata), `stream-json` (NDJSON events). |
| `--json-schema '<schema>'` | Force the answer to conform to a JSON Schema; result lands in `structured_output`. |
| `--allowedTools "Read,Edit,Bash"` | Pre-approve tools so no permission prompt blocks the run. Supports rule syntax: `"Bash(git diff *)"`. |
| `--disallowedTools "..."` | Explicit denylist. |
| `--permission-mode acceptEdits\|dontAsk` | Baseline instead of listing tools. `dontAsk` = locked-down CI (denies anything not in allow rules / read-only set). |
| `--append-system-prompt "..."` | Add instructions while keeping Claude Code's defaults (e.g. "You are a security reviewer"). |
| `--continue` / `--resume <session_id>` | Continue the last / a specific conversation. |
| `--bare` | Skip auto-discovery (hooks, skills, MCP, CLAUDE.md). **Recommended for CI** so runs are identical on every machine. Needs `ANTHROPIC_API_KEY` (it skips the OAuth keychain). |
| `--verbose` `--include-partial-messages` | Required companions for live token streaming with `stream-json`. |

**The JSON envelope.** `claude -p "..." --output-format json` returns one object. The fields you'll parse:

```json
{
  "type": "result",
  "subtype": "success",
  "is_error": false,
  "result": "The auth module validates JWTs and...",
  "session_id": "a1b2c3d4-...",
  "num_turns": 3,
  "duration_ms": 8421,
  "total_cost_usd": 0.0123,
  "usage": { "input_tokens": 4210, "output_tokens": 318,
             "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0 }
}
```

`total_cost_usd` is your per-invocation spend — log it and you have cost telemetry for free, no usage dashboard required.

### 🧠 Deep dive — Agent SDK vs Client SDK (don't confuse them)

The **Anthropic Client SDK** (`anthropic`) gives you the raw API: you send messages and you implement the tool-execution loop yourself. The **Agent SDK** (`claude_agent_sdk`) gives you Claude *with the loop already built* — the same agent loop, built-in tools (Read/Write/Edit/Bash/Glob/Grep/WebSearch...), and context management that power Claude Code.

```python
# Pseudocode — shapes only, not runnable as-is.
# Client SDK — YOU write the while-loop
response = client.messages.create(...)
while response.stop_reason == "tool_use":
    result = your_executor(response.tool_use)
    response = client.messages.create(tool_result=result, ...)

# Agent SDK — Claude runs the loop for you
async for message in query(prompt="Fix the bug in auth.py"):
    print(message)
```

For Phase 7 ("build your own agent") you want the **Agent SDK** — you're building an agent, not re-implementing the agent loop. Install names:

- Python: `pip install claude-agent-sdk` (requires Python **3.10+**) — import as `claude_agent_sdk`
- TypeScript: `npm install @anthropic-ai/claude-agent-sdk` (bundles the Claude Code binary; no separate install)

Both authenticate via `ANTHROPIC_API_KEY` (get one from the [Console](https://platform.claude.com/)). The options object is `ClaudeAgentOptions` in Python (snake_case fields: `allowed_tools`, `permission_mode`, `system_prompt`, `max_turns`) and a plain object in TS (camelCase: `allowedTools`, `permissionMode`).

### 🎥 DEMO — Claude as a pipeline step, then as a 30-line agent

**Part A — `claude -p` in a shell pipeline, parsed with `jq`**

1. Simplest possible headless call — text in, text out:

```bash
claude -p "In one sentence, what does package.json's build script do?"
```

2. Now ask for JSON and pull just the answer with `jq -r` (raw, no quotes):

```bash
claude -p "Summarize this project" --output-format json | jq -r '.result'
```

3. Pipe a real artifact in via stdin (Claude reads stdin, so it needs no Bash permission to fetch the diff):

```bash
git diff main | claude -p "List any typos in this diff as file:line — nothing else."
```

4. Capture cost and the answer separately from one call — this is the pattern your harness will use:

```bash
out=$(claude -p "Explain the auth flow" --output-format json)
echo "$out" | jq -r '.result'
echo "Spent: \$$(echo "$out" | jq -r '.total_cost_usd')  | session: $(echo "$out" | jq -r '.session_id')"
```

5. Force a typed answer with a JSON Schema and read `structured_output` (deterministic — no prose to regex):

```bash
claude -p "Extract the exported function names from src/auth.js" \
  --output-format json \
  --json-schema '{"type":"object","properties":{"functions":{"type":"array","items":{"type":"string"}}},"required":["functions"]}' \
  | jq '.structured_output.functions'
```

**Part B — a ~30-line Python SDK agent that runs a task and prints token cost**

6. Install and set your key:

```bash
pip install claude-agent-sdk
export ANTHROPIC_API_KEY=sk-ant-...     # PowerShell: $env:ANTHROPIC_API_KEY="sk-ant-..."
```

7. `agent.py` — runs a read-only task, streams messages, then prints cost + tokens from the final `ResultMessage`:

```python
# agent.py — a minimal Agent SDK task runner with cost telemetry
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage

async def main():
    options = ClaudeAgentOptions(
        allowed_tools=["Read", "Glob", "Grep"],   # read-only: safe to run unattended
        permission_mode="dontAsk",                  # no interactive prompts
        max_turns=6,
    )
    async for message in query(
        prompt="Find every TODO comment in this repo and summarize them as a bullet list.",
        options=options,
    ):
        if isinstance(message, ResultMessage):
            print("\n--- RESULT ---")
            print(message.result)
            print("\n--- TELEMETRY ---")
            print(f"cost_usd : {message.total_cost_usd}")
            print(f"turns    : {message.num_turns}   duration_ms: {message.duration_ms}")
            if message.usage:
                print(f"tokens   : in={message.usage.get('input_tokens')} "
                      f"out={message.usage.get('output_tokens')}")

asyncio.run(main())
```

8. Run it:

```bash
python agent.py
```

You get the task result *and* `cost_usd` / token counts — the exact telemetry an eval harness records per run. `ResultMessage` is a dataclass (use attribute access: `message.total_cost_usd`), but `usage` is a plain dict (use `.get(...)`).

> TypeScript equivalent of the core loop:
> ```typescript
> import { query } from "@anthropic-ai/claude-agent-sdk";
> for await (const message of query({
>   prompt: "Find every TODO comment and summarize them",
>   options: { allowedTools: ["Read", "Glob", "Grep"], permissionMode: "dontAsk" }
> })) {
>   if ("result" in message) console.log(message.result);
> }
> ```

### 🧪 LAB 7.1 — Headless CI gate: Claude reviews the diff and fails on issues (40 min)

Build a CI step that makes Claude a blocking reviewer. Deliverable: a script + a GitHub Actions workflow committed to your repo.

1. Create `scripts/ai-review.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail

DIFF=$(git diff origin/main...HEAD)
[ -z "$DIFF" ] && { echo "No diff to review."; exit 0; }

RESP=$(printf '%s' "$DIFF" | claude --bare -p \
  --append-system-prompt "You are a strict senior reviewer. Review ONLY this diff for bugs, security issues, and obvious test gaps." \
  --output-format json \
  --json-schema '{"type":"object","properties":{"verdict":{"type":"string","enum":["pass","fail"]},"issues":{"type":"array","items":{"type":"string"}}},"required":["verdict","issues"]}')

echo "$RESP" | jq -r '.structured_output.issues[]?' | sed 's/^/  - /'
echo "Cost: \$$(echo "$RESP" | jq -r '.total_cost_usd')"

VERDICT=$(echo "$RESP" | jq -r '.structured_output.verdict')
if [ "$VERDICT" = "fail" ]; then
  echo "AI review: FAIL — blocking merge."; exit 1
fi
echo "AI review: PASS"
```

2. Add `.github/workflows/ai-review.yml`:

```yaml
name: AI Review
on: [pull_request]
jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }   # need full history for the diff
      - name: Install Claude Code
        run: npm install -g @anthropic-ai/claude-code
      - name: Run AI review
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: bash scripts/ai-review.sh
```

3. Locally, introduce an obvious bug (e.g. an off-by-one or a hardcoded secret), commit on a branch, and run `bash scripts/ai-review.sh`. Confirm it prints the issue, prints a cost, and **exits non-zero**.
4. Commit both files. **Done when** a clean diff exits 0 and a buggy diff exits 1 with a printed reason — i.e. Claude gates the merge.

> ### 💸 Before you ship this: cap the spend
>
> You just put an LLM in the critical path of every PR, on infrastructure you don't
> watch in real time. That's a cost-safety problem, and it's the QA-relevant one: an
> agent that loops on a huge diff, gets retried by a flaky runner, or fires on a
> 5,000-file dependency bump can quietly run up a bill nobody notices until the invoice.
> Three guardrails, cheapest first:
>
> - **Bound the work per run.** For an agentic invocation, `--max-turns` caps the loop so
>   a confused agent can't spin. For this one-shot review, cap the *input*: truncate the
>   diff (`head -c 200000`) and **skip oversized diffs entirely** rather than paying to
>   review a 400-file refactor Claude can't hold anyway.
> - **Fail the job on a per-run cost ceiling.** You already parse `total_cost_usd` — gate
>   on it. This turns a runaway into a failed build (loud, free to notice) instead of a
>   silent line item:
>
>   ```bash
>   COST=$(echo "$RESP" | jq -r '.total_cost_usd')
>   MAX_COST=0.50
>   if awk "BEGIN{exit !($COST > $MAX_COST)}"; then
>     echo "AI review cost \$$COST exceeded \$$MAX_COST cap — failing job to flag it."
>     exit 1
>   fi
>   ```
>
> - **Cap the blast radius at the account.** Set a hard monthly spend limit in the
>   provider console and a separate CI-only API key, so a bug in *any* workflow can't
>   drain the whole budget. The console cap is the backstop the code can't bypass.
>
> The mindset transfers directly to Phase 5: an unattended eval sweep is the same
> problem at 100× the volume. `run_grid` checks the budget *before* every call for
> exactly this reason. Learn the reflex here, on one PR, where a mistake costs cents.

### 🧪 LAB 7.2 — A tiny SDK agent with a permission guardrail (30 min)

Extend the DEMO's `agent.py` into a deliberately constrained agent and prove the guardrail holds.

1. Copy `agent.py` → `todo_agent.py`. Keep `allowed_tools=["Read", "Glob", "Grep"]` (read-only).
2. Add a **tool-permission callback** so you can observe and veto tool calls in code. In Python pass `can_use_tool` to `ClaudeAgentOptions`; the callback receives the tool name + input and returns an allow/deny decision *(exact callback signature: verify against https://code.claude.com/docs/en/agent-sdk/permissions for your installed version)*. Log every requested tool to stdout.
3. Change the prompt to ask the agent to **modify** a file (e.g. "delete the first TODO you find"). Because only read tools are allowed, the write must be refused — capture and print the refusal rather than crashing.
4. Print the final `total_cost_usd` and `usage` token counts.
5. **Done when** `todo_agent.py` (a) completes a read-only summary task, (b) logs every tool request, (c) refuses the write attempt, and (d) prints cost + tokens. Commit it — this is the seed of your Phase 7 agent.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Expecting `-p` to be interactive | Script hangs waiting for input, or `/login` "does nothing" | `-p` is one-shot and non-interactive; interactive dialogs like `/login` aren't available. Pre-approve with `--allowedTools` / `--permission-mode`. |
| Parsing `text` output with `jq` | `jq` errors — it's prose, not JSON | Add `--output-format json` first, then `jq -r '.result'`. |
| No `ANTHROPIC_API_KEY` in CI with `--bare` | Auth failure on the runner | `--bare` skips the OAuth keychain — set `ANTHROPIC_API_KEY` as a secret; CLI subscription auth won't carry into CI. |
| Pip can't find `claude-agent-sdk` | `No matching distribution found` | Interpreter is < 3.10. Check `python3 --version` (or `py --version` on Windows); upgrade to 3.10+. |
| Treating `usage` as a dataclass | `AttributeError: 'dict' object has no attribute 'input_tokens'` | `ResultMessage` is a dataclass (`message.total_cost_usd`), but `usage` is a **dict** — use `message.usage.get("input_tokens")`. |
| Shallow checkout in CI | `git diff origin/main...HEAD` is empty | `actions/checkout` with `fetch-depth: 0` so the base ref exists. |

### ❓ Quiz

1. Which single flag turns `claude` from an interactive REPL into a non-interactive process you can pipe and put in CI? *(`-p` / `--print`)*
2. You need the answer, the session id, and the dollar cost from one headless call. What output format do you request, and which three JSON fields do you read? *(`--output-format json`; `.result`, `.session_id`, `.total_cost_usd`)*
3. Why is `--bare` recommended for CI, and what must you supply because of it? *(It skips auto-discovery of hooks/skills/MCP/CLAUDE.md so runs are identical everywhere; because it also skips the OAuth keychain you must set `ANTHROPIC_API_KEY`.)*
4. What's the difference between the Agent SDK and the Anthropic Client SDK? *(Client SDK = raw API, you implement the tool loop; Agent SDK = Claude runs the agent loop with built-in tools for you.)*
5. In the Python SDK, how do you read the cost vs. the input-token count off the final message? *(`message.total_cost_usd` — attribute access on the `ResultMessage` dataclass; `message.usage.get("input_tokens")` — key access, because `usage` is a dict.)*
6. How would you force a headless answer into a typed shape your test can assert on without regex? *(`--output-format json` with `--json-schema '<schema>'`, then read `.structured_output`.)*

### ✅ Checkpoint

**Module 7 complete when:** your repo contains (a) a committed CI step where `claude -p ... --output-format json` reviews the diff and **exits non-zero on a real issue** (LAB 7.1), and (b) a runnable Agent SDK script (`todo_agent.py`) that completes a read-only task, logs/limits tool use, refuses a write it isn't permitted, and prints `total_cost_usd` plus token usage (LAB 7.2).

---

## Module 8 — Spec-Driven Development & Verification Loops — Prove It Works (~3h)

> 🎥 *Video module — recommended length: 20 min*

### 🪝 The hook

A teammate asks the agent to "add rate limiting to the login endpoint." Twenty minutes later it proudly reports done. The build is green. The code is clean. It also rate-limits by *username*, not by IP — so an attacker just rotates usernames and walks straight through. The agent solved a problem *correctly*. It was the wrong problem.

Here's the trap you already know from test automation: a passing Selenium suite tells you the code does what the *tests* say, not what the *requirement* says. The agent is the same. Left to "does this look right?", it optimizes for *plausible*, not *correct*. In Selenium you fixed this with an explicit assertion — `assertEquals(expected, actual)`, not `assertTrue(pageLooksFine)`. Spec-driven development is that exact discipline pointed at your own dev workflow: **write the spec, plan read-only, implement, then gate on a runnable check the agent cannot talk its way past.**

This module is the philosophical core of the whole bootcamp. "Give the agent a verifiable success criterion" is *literally the job* you'll be doing in Phases 4–7 when you build evals and harnesses. Here you practice it on yourself first.

### 🧠 The 60-second answer

Two questions, two different failures, two different defenses:

| Question | Failure if you skip it | Defense |
|---|---|---|
| Did we solve the **RIGHT** problem? | Agent ships the wrong feature, beautifully | **SPEC** + **read-only plan** (align before any code) |
| Did we solve it **CORRECTLY**? | Agent asserts success, edge cases broken | **Verification gate** (runnable PASS/FAIL, not "looks right?") |

The loop, in order:

```
SPEC.md ──► PLAN (plan mode, read-only) ──► IMPLEMENT ──► VERIFY (gate)
   │              │                              │            │
 "what &        "which files,                "write the    tests PASS,
  why, +         what flow,                   code +        lint PASS,
  how I'll       what's out                   tests"        diff vs spec
  verify"        of scope"                                  ── else loop ──┘
```

The non-negotiable rule: **the agent never decides it's done — a check does.** You become the verification loop only until you've handed the agent something that produces pass-or-fail. Then the loop closes on its own (Claude Code best practices call this exact pattern out: *"Give Claude something that produces a pass or fail, and the loop closes on its own."*).

### 💡 Why this makes you faster (and a better agent tester)

| Practice | Productivity payoff vs naive prompting | Pays off later when TESTING agents (Phases 4–7) |
|---|---|---|
| Write a SPEC first | Catches "wrong problem" in 5 min of reading, not 40 min of re-work | A spec **is** an eval rubric. Success criteria you write here become assertions you write there. |
| Plan mode (read-only) | Agent can't burn tokens half-building the wrong thing | Teaches the explore→plan→act loop you'll instrument and measure in agent harnesses |
| Runnable verification gate | No "does this look right?" round-trips; agent self-corrects against the check | This **is** an eval: deterministic, machine-readable PASS/FAIL. Same muscle as building a grader. |
| Show evidence, not assertions | You review test output, not re-run everything by hand | Trains you to demand reproducible signals — the core of trustworthy eval results |
| Separate "right" from "correct" | Fewer silent regressions shipped | Exactly the two axes you'll grade agents on: task success vs. solution quality |

The bridge from your old life: in pytest you never trusted "the function ran without exception" — you asserted on the return value. Spec-driven dev refuses to trust "the agent ran without complaint." Same instinct, bigger blast radius.

### 🧠 Deep dive — the 2025–26 spec-driven movement (tools are interchangeable; the discipline isn't)

Through 2025 the industry converged on the same idea under different brand names:

- **GitHub Spec Kit** — an open toolkit that scaffolds `spec → plan → tasks → implement` as explicit artifacts/commands.
- **AWS Kiro** — an IDE built around `requirements.md` / `design.md` / `tasks.md` generated before code.
- **Claude Code** — bakes the same loop into the harness primitives: **plan mode**, **`SPEC.md` + fresh session**, **`/goal` conditions**, **Stop hooks**, and **subagent review**.

Thoughtworks framed it bluntly in their 2025 SDD write-up: the spec, not the code, becomes the durable source of truth — code is the *output*, the spec is the *intent*. DeepLearning.AI shipped a whole short course ("Spec-Driven Development with Coding Agents") on it.

Don't tool-worship. The artifacts (`spec.md`, `plan.md`, `tasks.md`) and the gate matter; which vendor prints them does not. Claude Code gives you everything you need natively — no extra install. That's what we use.

### 🧠 Deep dive — three strengths of "hard gate," weakest to strongest

Claude Code's best-practices doc lists the escalating ways to enforce a check. Know all three:

1. **In one prompt** — "write the function, run the tests, iterate until they pass." The check lives in your instruction. Good for a single feature in an attended session.
2. **Across a session — `/goal`** — set the passing check as a goal condition. A separate evaluator re-checks every turn and Claude keeps working until it holds. Survives context churn.
3. **Deterministic — Stop hook** — a `Stop` hook runs your check script and *blocks the turn from ending* until it passes. This is the unattended, can't-skip-it gate. (Claude Code overrides the hook after **8 consecutive blocks** to avoid an infinite loop — so the gate must be *achievable*, not aspirational.)

`/goal` and the Stop hook are what let an **unattended** run finish correctly without you babysitting it. That property — "correct without a human watching" — is the entire premise of an automated eval harness.

### 🎥 DEMO — Spec → plan → implement → verification gate on one small feature

Feature: a `slugify(title)` helper for a blog. Small on purpose — the *loop* is the lesson, not the feature.

**1. Write the spec first (you write this, or have Claude interview you and write it).**

`SPEC.md`:
```markdown
# SPEC: slugify(title) helper

## Goal
Convert a human blog title into a URL-safe slug.

## Behavior (verifiable)
- Lowercase everything.
- Spaces and underscores → single hyphen.
- Strip characters that aren't [a-z0-9-].
- Collapse repeated hyphens; trim leading/trailing hyphens.
- Empty or all-punctuation input → returns "" (NOT an error).

## Examples (these become the tests)
| input                       | output            |
|-----------------------------|-------------------|
| "Hello World"               | "hello-world"     |
| "  Spaces  & Symbols!! "    | "spaces-symbols"  |
| "C++ vs Rust__2026"         | "c-vs-rust-2026"  |
| "!!!"                       | ""                |

## Out of scope
- Unicode transliteration (é→e). Not now. Document the limitation.

## Done when
- `pytest tests/test_slugify.py` exits 0 (all example rows pass).
- `ruff check .` exits 0.
```

The `## Examples` and `## Done when` sections are the load-bearing parts. They are unambiguous PASS/FAIL — no "does this look right?" anywhere.

**2. Plan in plan mode (read-only — the agent CANNOT edit files here).**

Enter plan mode by pressing **Shift+Tab** to cycle permission modes until the prompt shows *plan mode* (or launch with `claude --permission-mode plan`). Then:

```txt
claude (plan mode)
> Read @SPEC.md and the existing @src/ layout. Where should slugify live,
  what does the test file look like, and what edge cases in the spec are
  easiest to get wrong? Produce a plan. Do not write any code yet.
```

Claude reads, answers, and proposes a plan **without touching the filesystem**. Press **Ctrl+G** to open the plan in your editor and tighten it before approving. This is your "did we agree on the RIGHT thing" gate. If the plan says "slugify will throw on empty input" — stop, that contradicts the spec, fix it *now* for free.

**3. Implement (switch out of plan mode; tell it to write the tests too).**

```txt
claude (default mode)
> Implement slugify per @SPEC.md and your approved plan. Write
  tests/test_slugify.py covering every row in the Examples table,
  including "!!!" -> "". Run `pytest -q` and fix failures until green.
```

Note what we did *not* say: we never said "make it work." We pointed at a runnable check.

**4. The verification gate — make it deterministic so a tired you (or an unattended run) can't skip it.**

Drop a check script the agent must satisfy.

`scripts/verify.sh`:
```bash
#!/usr/bin/env bash
set -euo pipefail
ruff check .
pytest -q tests/test_slugify.py
echo "VERIFY OK"
```

Now wire a **Stop hook** so the turn cannot end until `verify.sh` passes. Edit `.claude/settings.json` (or run `/hooks`):

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "bash scripts/verify.sh"
          }
        ]
      }
    ]
  }
}
```

If `verify.sh` exits non-zero, the hook's failure feeds back and Claude keeps working instead of stopping. To make the block explicit and give Claude a reason, a hook script can also emit JSON on exit 0:

```bash
# inside a wrapper, when checks fail:
echo '{"decision":"block","reason":"verify.sh failed — tests or lint not green; fix before stopping"}'
```

(Per the hooks docs: `Stop` supports `{"decision":"block","reason":"..."}`, which *prevents Claude from stopping and continues the conversation*. Note `Stop` takes **no matcher** — it always fires. And recall the 8-consecutive-block override, so keep the gate achievable.)

**5. Confirm with evidence, not vibes.**

```txt
> Show me the exact pytest output and the ruff exit code.
```

You review the *evidence* — `4 passed`, `ruff` exit 0 — which is faster than re-running it yourself and works even in sessions you weren't watching. That's the whole game.

### 🧪 LAB 8.1 — Ship one feature spec-first with an automated gate (60–75 min)

Pick a genuinely small feature in your repo (a validator, a formatter, a parser, a small endpoint). Deliver, **in this order**, committed to your repo:

1. **`SPEC.md`** at the feature's folder, with: Goal, verifiable Behavior, an **Examples table** (≥4 rows incl. one edge case), an **Out of scope** line, and a **`## Done when`** section listing the *exact commands* that must pass.
2. **An approved plan.** Run plan mode (Shift+Tab → plan, or `--permission-mode plan`), have Claude produce a plan from `SPEC.md`, edit it with Ctrl+G, and paste the final plan into `tasks/plan-<feature>.md`.
3. **Implementation + tests** generated against the spec's Examples table. Every example row is a test case.
4. **`scripts/verify.sh`** that runs your linter + test command and prints `VERIFY OK`.
5. **A Stop hook** in `.claude/settings.json` that runs `verify.sh`, so the agent cannot declare done while red.

**Deliverable proof:** a terminal capture (or committed log) showing `verify.sh` first FAILING (introduce a deliberate bug), the agent self-correcting, then PASSING — plus the green commit. The failing-then-passing transcript is the point: it proves the gate actually bites.

> Stretch (LAB 8.2, optional, +20 min): convert the gate into a `/goal` condition instead of a hook, and add an adversarial subagent review — `Use a subagent to review the diff against SPEC.md; report only gaps that affect correctness or stated requirements.` Compare what the subagent catches that the tests didn't.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Spec says "works well" / "looks good" | Agent self-grades as done; you find bugs later | Replace prose with an **Examples table** + exact `## Done when` commands. If it isn't runnable, it isn't a criterion. |
| Skipping plan mode on a multi-file change | Agent half-builds the wrong design, you revert a big diff | Plan mode (read-only) first; approve the plan *before* any edit. Skip planning only for one-sentence diffs. |
| Verification = "run it and eyeball output" | Passes on your machine, breaks the case you didn't look at | Encode the check as a script with a non-zero exit on failure; let the hook/`/goal` enforce it. |
| Gate that can never go green | Hook blocks 8 times, Claude Code overrides it, turn ends anyway | Keep the gate *achievable* and fast; verify the script passes manually once before trusting the hook. |
| Stuffing the spec into a polluted session | Agent "forgets" earlier spec, contradicts it | Write `SPEC.md`, then `/clear` (or a **fresh session**) to implement against the file with clean context. |

### ❓ Quiz

1. A spec says "the search should feel fast." Why is this a bad success criterion, and how do you rewrite it? *(It's not runnable — the agent can self-declare success. Rewrite as a measurable check, e.g. "p95 of `bench_search.py` < 200ms; the bench script exits 0.")*
2. What is the one thing plan mode guarantees that default mode does not? *(It's read-only — the agent reads and plans but cannot modify the filesystem, so you align on the RIGHT approach before any code is written.)*
3. Why use a **Stop** hook for the gate rather than a **PostToolUse** hook? *(`PostToolUse` runs after a tool already executed and cannot block the turn; `Stop` can return `{"decision":"block"}` to prevent the turn from ending until the check passes — that's what makes it a true gate.)*
4. Name the two distinct questions spec-driven development separates, and which artifact defends each. *("Did we solve the RIGHT problem?" → SPEC + read-only plan. "Did we solve it CORRECTLY?" → the runnable verification gate.)*
5. How does writing a verifiable spec here directly transfer to building agent evals in Phase 4+? *(A spec's success criteria are an eval rubric; its Examples table is a set of assertions/test cases; the verification gate is a deterministic grader. Same discipline, applied to an agent instead of your own code.)*

### ✅ Checkpoint

**Module 8 complete when:** your repo contains a committed feature whose `SPEC.md` has runnable `## Done when` criteria, a saved approved plan, tests covering every spec example, and a `scripts/verify.sh` wired to a Stop hook (or `/goal`) — **and** you can show a transcript where the gate FAILS on a deliberate bug, the agent self-corrects, and the gate then PASSES. If "done" was ever decided by the agent saying so rather than a check going green, you're not done.

---

## Module 9 — The Peer Landscape: Codex CLI, Cursor, Gemini CLI, Copilot CLI (~2h)

> 🎥 *Video module — recommended length: 14 min*

### 🪝 The hook

You spent eight modules getting fluent in Claude Code. Now your team lead drops this in standup: *"Phase 4 harness has to evaluate **Copilot CLI**, not Claude Code. Can you do that?"*

If you'd tool-locked everything into Claude Code, your stomach drops. But here's the 2026 reality that saves you: the same `task.md`, the same MCP server, and the same `SKILL.md` you wrote in Module 7 run — *unchanged* — inside Codex, Cursor, Gemini, and Copilot. The agent shell is different; the harness around it is mostly the same.

This is the Selenium lesson all over again. You never married yourself to ChromeDriver — you learned the **WebDriver protocol** so any browser was just a capability flag. Agentic CLIs are at that same inflection point: MCP is the WebDriver of agents. Learn the portable layer, and switching the agent under test costs you a config file, not a rewrite.

### 🧠 The 60-second answer

Four serious peers to Claude Code, all terminal-first agentic coding tools as of 2026:

| Tool | One-liner | Install |
|---|---|---|
| **OpenAI Codex CLI** | OS-sandboxed agent, GPT-5.x, scriptable `codex exec` | `npm i -g @openai/codex` |
| **Cursor** | AI IDE **+** a headless `cursor-agent` CLI that shares the editor's config | `curl https://cursor.com/install -fsS \| bash` |
| **Gemini CLI** | Open-source (Apache 2.0), 1M-token context, free tier | `npm i -g @google/gemini-cli` |
| **GitHub Copilot CLI** | GitHub-native, ships with GitHub MCP preconfigured, `/delegate` to cloud | `npm i -g @github/copilot` |

The thing to burn into memory:

```
   PORTABLE (write once, runs everywhere)        TOOL-SPECIFIC (re-learn per tool)
   ────────────────────────────────────────      ──────────────────────────────────
   • MCP servers  (universal protocol)            • hooks (each tool's own schema)
   • SKILL.md agent skills                        • settings.json / config keys
   • AGENTS.md project instructions               • slash-command dirs & names
   • task prompts / eval fixtures                 • permission/sandbox model
```

Your job as a tester: **know the landscape you'll be evaluating**, and keep your investment in the portable column.

### 💡 Why this makes you faster (and a better agent tester)

| Skill | Productivity payoff now | Pays off when TESTING agents (Phases 4–7) |
|---|---|---|
| Knowing each tool's headless flag | You can script *any* of them in CI today | The harness invokes the agent non-interactively — you need the right `-p`/`exec` entry point per tool |
| MCP is universal | Build one MCP tool, every agent can use it | One eval fixture (a mock MCP server) tests tool-calling across **all four** agents |
| `SKILL.md` / `AGENTS.md` are cross-tool | Port your Module 7 skill to Copilot with zero edits | You can hold the *task definition* constant and vary only the agent — a clean A/B |
| Reading traces/output formats | Spot when a tool silently no-ops vs. acts | Trace parsing is 80% of building an eval harness; every tool emits `--output-format json` differently |
| Decision matrix literacy | Pick the right tool per job, no hype | You'll justify "why Copilot for this benchmark" to stakeholders with facts |

### 🧠 Deep dive — the portable layer (this is the whole point)

**MCP (Model Context Protocol) is now universal.** As of 2026 all four peers consume MCP servers — same JSON-RPC, same `mcpServers` config block, just different file locations:

| Tool | MCP config location |
|---|---|
| Claude Code | `.mcp.json` (project) / `~/.claude.json` |
| Codex CLI | `~/.codex/config.toml` `[mcp_servers]` |
| Cursor | `.cursor/mcp.json` (shared with the editor) |
| Gemini CLI | `~/.gemini/settings.json` → `mcpServers` |
| Copilot CLI | `~/.copilot/mcp-config.json` or project `.mcp.json` |

Write the MCP server once (Module 8). Point five different agents at it. That's the leverage.

**`SKILL.md` skills travel.** The `skill-name/SKILL.md` folder format you authored in Module 7 is recognized by Claude Code, Copilot CLI (`/SKILL-NAME` or auto-invoked), and Codex Agent Skills. The body is plain Markdown instructions — no tool-specific runtime.

**`AGENTS.md` is the emerging cross-tool standard for project instructions.** Codex, Copilot CLI, and Cursor all read `AGENTS.md` from the repo root (Claude Code uses `CLAUDE.md`, but increasingly reads `AGENTS.md` too — *verify in your version*). One file, consistent behavior across delegated work, models, and sessions.

> ⚠️ **Caveat for testers:** "portable" ≠ "identical." A skill that *loads* in two tools may still behave differently because the underlying model, sandbox, and tool-permission defaults differ. The format ports; the *behavior* is exactly what your harness exists to measure. Never assume — verify.

### 🧠 Deep dive — what's tool-specific (don't try to port these)

- **Hooks.** Claude Code's `PreToolUse`/`PostToolUse` hook schema in `settings.json` is Claude-specific. Copilot, Codex, and Gemini each have their own (or none). Hooks do **not** port — re-learn per tool.
- **Sandboxing model.** Codex CLI enforces OS/kernel-level sandboxing the agent *cannot* talk its way around (great for unattended CI). Claude Code uses a permission-prompt + allow-list model. Different safety contracts → different test assumptions.
- **Slash commands & their directories.** `.cursor/commands/`, `.github/agents/`, Claude's `.claude/commands/` — similar idea, different paths and frontmatter.

### 🎥 DEMO — same task, two agents, compare the trace

Goal: run **one identical task** through Claude Code and one peer (Copilot CLI), headless, and diff the output. This is a miniature version of the Phase 4 harness.

1. **Pick a deterministic, checkable task.** Put it in a file so it's byte-identical for both tools:

   ```bash
   cat > task.md <<'EOF'
   In this repo, count the number of Python files under src/,
   then write the count to a new file called COUNT.txt.
   Output only the final number. Do not modify any other file.
   EOF
   ```

2. **Run it in Claude Code, headless, JSON output:**

   ```bash
   claude -p "$(cat task.md)" --output-format json > claude_run.json
   ```

3. **Run the SAME task in Copilot CLI, headless:**

   ```bash
   # one-time: npm install -g @github/copilot && copilot   (auth with GitHub)
   copilot -p "$(cat task.md)" --allow-all-tools --log-level debug > copilot_run.log 2>&1
   ```

   (`--allow-all-tools` is the non-interactive auto-approve — the analogue of Claude's permission allow-list. *Verify the exact flag in your version.*)

4. **Diff what each agent actually DID, not just the final number:**

   ```bash
   # Did both produce COUNT.txt with the same value?
   git status --porcelain
   cat COUNT.txt

   # Inspect the traces side by side
   jq '{result, total_cost_usd, num_turns}' claude_run.json   # the JSON envelope
   jq '[.. | .name? // empty]' claude_run.json                # every tool call, in order
   less copilot_run.log                                       # textual trace
   ```

5. **What to look for (this is the tester's eye):**
   - Did each agent stay in scope (only `COUNT.txt` touched), or did one edit extra files? `git status` is your oracle.
   - How many tool calls / turns did each take to reach the same answer? (efficiency signal)
   - Did the *output format* differ — Claude's clean JSON envelope vs. Copilot's debug log? Your harness must parse both.
   - Same number? Same side effects? If not, you just found a **behavioral divergence** — exactly the kind of finding Phases 4–7 are built to surface.

> Repeat step 3 with `codex exec "$(cat task.md)"` or `gemini -p "$(cat task.md)" --output-format json` if you have those installed — the task file never changes, only the agent shell.

### 🧪 LAB 9.1 — Run one alternative tool on a real task and compare (45 min)

**Deliverable:** a `peer-comparison/` folder committed to your repo containing the task, both run logs, and a 5-bullet writeup.

1. Install **one** peer tool (Codex CLI, Cursor's `cursor-agent`, Gemini CLI, or — recommended, since Phase 4 targets it — **Copilot CLI**). Authenticate.
2. Take a **real** task from your own repo (e.g. "add a docstring to every function in `utils.py`" or "write a failing test for the `parse_date` bug"). Save the prompt to `peer-comparison/task.md`.
3. Run it headless in **Claude Code** and in your chosen peer. Capture both runs (`--output-format json` where supported; otherwise a debug log).
4. Write `peer-comparison/COMPARISON.md` with **exactly 5 bullets**, one each:
   - **Setup friction** — install + auth difficulty vs. Claude Code.
   - **Result correctness** — did it complete the task? Same diff?
   - **Trace quality** — how easy was the output to parse for a harness?
   - **Scope discipline** — did it touch only what it should? (use `git status`)
   - **Portability check** — did your `AGENTS.md` / MCP / `SKILL.md` work unchanged?
5. `git add peer-comparison/ && git commit -m "Module 9: peer tool comparison"`.

### 🧪 LAB 9.2 (optional, 20 min) — Prove MCP portability

Point your Module 8 MCP server at the peer tool you installed (add it to that tool's MCP config — see the Deep Dive table). Ask the agent to call one of its tools. Confirm in the trace that the **same MCP server** is invoked by a **different agent**. Add a 6th bullet to `COMPARISON.md`: *"MCP server X worked in tool Y with zero code changes — only config path differed."*

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Assuming every tool uses `-p` for headless | Codex hangs waiting for input / errors | Codex uses `codex exec "<task>"`, not `-p`. Each tool has its own non-interactive entry point — check its docs |
| Forgetting the auto-approve flag in CI | Agent stalls on a permission prompt forever | Copilot: `--allow-all-tools`; Cursor: `--force`/`--yolo`; Claude: allow-list. No prompt-handling = hung CI job |
| Treating "portable format" as "portable behavior" | Same skill, different results, you call it a bug | The format ports; behavior depends on model + sandbox. That divergence is the *signal*, not noise — measure it |
| Trusting a blog that says tool X is "dead/retired" | You skip a tool that's actively shipping | Verify against the official repo/changelog (Gemini CLI was at v0.49.0 in June 2026 despite churn rumors) |
| Comparing tools with non-deterministic tasks | Runs differ every time, no conclusion | Use a checkable task with a clear oracle (file exists? exact number? `git status` clean?) |

### ❓ Quiz

1. Your harness in Phase 4 must drive the agent without a human pressing keys. What is the headless entry point for (a) Claude Code, (b) Codex CLI, (c) Copilot CLI? *(a) `claude -p`; (b) `codex exec`; (c) `copilot -p --allow-all-tools`)*
2. You wrote one MCP server. Name two of the four peer tools that can consume it unchanged, and where each stores its MCP config. *(Any two: Codex `~/.codex/config.toml`; Cursor `.cursor/mcp.json`; Gemini `~/.gemini/settings.json`; Copilot `~/.copilot/mcp-config.json` — all speak the same MCP protocol)*
3. Which of these is **tool-specific** and will NOT port across agents: an MCP server, a `SKILL.md`, a `PreToolUse` hook, an `AGENTS.md`? *(the hook — hook schemas are per-tool)*
4. Why is a non-deterministic task a bad choice for comparing two agents? *(no stable oracle — output varies run-to-run, so differences can't be attributed to the tool)*
5. Which peer ships with the GitHub MCP server already configured, and why does that matter for a GitHub-centric eval? *(Copilot CLI — it can read issues/merge PRs out of the box, so your harness tests real GitHub tool-calling without setup)*

### ✅ Checkpoint

**Module 9 complete when:** you have a `peer-comparison/COMPARISON.md` in your repo with a 5-bullet (or 6 with Lab 9.2) writeup comparing Claude Code against **one** peer tool on a **real, checkable task you ran headless in both**, and you can name — from memory — the headless flag and MCP config location for that peer.

---

**Official references (verify exact flags against your installed version):**
- OpenAI Codex CLI — https://developers.openai.com/codex/cli
- Cursor (IDE + CLI) — https://cursor.com/docs/cli
- Gemini CLI — https://github.com/google-gemini/gemini-cli
- GitHub Copilot CLI — https://docs.github.com/copilot
- Coding-agent landscape / benchmarks — https://artificialanalysis.ai/agents/coding

---

## 🏆 Capstone — Your Agentic Toolkit (~4 h)

> 🎥 *Video module — recommended length: 18 min*

### 🪝 The hook

In 2019 your portfolio was a Selenium repo: a `BasePage`, a few `@pytest.mark.parametrize` suites, a clean `conftest.py`. That repo got you interviews because a stranger could clone it, read it, and see *how you think about automation* in ten minutes.

This capstone is the 2026 version of that repo. Not "I used Claude Code." Anyone can type into a chat box. The artifact is a **public `.claude` toolkit** — a Skill you wrote, a subagent you scoped, an MCP server you built, a hook that enforces a gate, and a headless run that proves you can automate Claude itself. Plus a real session trace with real numbers: *"this task took 47 minutes and 38k tokens by hand-prompting; 9 minutes and 11k tokens with the toolkit."*

When a hiring manager for an AI-harness role reads that README, the sentence they walk away with is the one you want: **"This person is a power-user of agentic tooling — here's the kit."** That sentence is the deliverable. Everything below is how you earn the right to say it.

### 🧠 The 60-second answer

You ship **one public repo** (dotfiles-style) containing five working artifacts, one instrumentation trace, and a README a stranger can reproduce.

| # | Artifact | Lives at | Proves you can… |
|---|---|---|---|
| 1 | Custom **Skill** | `.claude/skills/<name>/SKILL.md` | Package a repeatable workflow as reusable context |
| 2 | Custom **subagent** | `.claude/agents/<name>.md` | Scope a focused agent with its own tools + prompt |
| 3 | Minimal **MCP server** (1 tool) | `mcp/server.py` + registered | Extend the agent with a tool *you* built |
| 4 | **Hook** that enforces a gate | `.claude/settings.json` (+ hook script) | Make the harness enforce policy, not vibes |
| 5 | **Headless / SDK** automation | `automation/run.sh` or `automation/agent.py` | Drive Claude non-interactively (CI-ready) |
| ⊕ | **Instrumentation trace** | `traces/<task>.json` + `PRODUCTIVITY.md` | Quantify your own speed-up (preview of Phase 4) |

Pass bar: **85 / 100** on the rubric. The repo is the resume line; the trace is the receipt.

```
your-agentic-toolkit/
├── README.md              ← stranger-reproducible: what + why + how-to-run
├── PRODUCTIVITY.md        ← before/after, real time + token numbers
├── .claude/
│   ├── skills/<name>/SKILL.md
│   ├── agents/<name>.md
│   └── settings.json      ← hook gate
├── mcp/
│   └── server.py          ← 1 tool, FastMCP
├── automation/
│   └── run.sh             ← headless: claude -p ... --output-format json
└── traces/
    └── <task>.json        ← captured session trace + token log
```

### 💡 Why this makes you faster (and a better agent tester)

| Capstone piece | Productivity payoff now | Pays off when you TEST agents (Phases 4–7) |
|---|---|---|
| Skill | Stop re-typing the same workflow prompt | A Skill *is* a test fixture — versioned, diffable, the unit you mutate in eval runs |
| Subagent | Isolate noisy work; protect main context | You'll wrap target agents as subagents and assert on their reports |
| MCP server | Give the agent a deterministic tool | Phase 4's capture harness is an MCP/tool boundary — you've now built one end |
| Hook | Enforce gates without watching | Hooks are policy probes: deny-on-violation is exactly how you red-team an agent |
| Headless / SDK | One command instead of a session | Phase 4 *is* headless: `claude -p --output-format json` is your agent driver |
| Instrumentation | Know your real baseline | You can't eval what you can't measure. This trace is your first datapoint. |

The through-line: **every artifact here becomes a component of a test harness later.** You're not just learning to drive the agent faster — you're building the parts you'll point *at* an agent under test.

### 🧠 Deep dive — the instrumentation trace (explicit Phase 4 preview)

This is the piece most people skip, so it's where you stand out. The goal: for **one real task** you actually did this week, capture a machine-readable trace and quantify the delta.

The cleanest capture path is headless JSON, because every turn, tool call, and the final token usage come back as structured data instead of scrollback:

```bash
# Capture a full trace as newline-delimited JSON events
claude -p "Refactor the flaky retry logic in tests/test_checkout.py and explain each change" \
  --output-format stream-json \
  --verbose \
  > traces/refactor-retry.jsonl

# Or a single JSON object with the result + usage block
claude -p "Summarize today's failing CI and propose the smallest fix" \
  --output-format json \
  > traces/ci-triage.json
```

The `json` / `stream-json` output includes a `usage` block (input/output tokens) and the result — that's your token log. Record wall-clock time separately (a `time` prefix or a stopwatch is fine for v1).

Then `PRODUCTIVITY.md` reports the honest comparison:

```markdown
## Task: refactor flaky retry logic in checkout suite

| Approach            | Wall-clock | Tokens (in/out) | Notes |
|---------------------|-----------:|----------------:|-------|
| Naive hand-prompting|     47 min |   31k / 7k = 38k | 5 re-prompts, lost context twice |
| With toolkit        |      9 min |    8k / 3k = 11k | flaky-detector MCP + retry-Skill   |
| **Delta**           | **−81 %**  |   **−71 %**     | mostly fewer re-explains |

Method: same task, same repo state (git stash), measured back-to-back on 2026-06-26.
Caveat: I'd done a similar refactor before, so some speed-up is familiarity, not tooling.
```

That last caveat line is worth points. **Honest measurement beats an impressive-but-fake number** — and in Phase 4 you'll learn the rigorous version (controlled trace capture, the Agent Driver). This is the gateway drug. Docs: https://code.claude.com/docs/en/agent-sdk/headless

> Selenium bridge: this is your old `pytest --durations=10` instinct — you never trusted "it feels faster," you measured it. Same reflex, new target.

### 🎥 DEMO — build the five artifacts end-to-end

Assume an empty public repo `your-agentic-toolkit/` you've cloned locally.

**1. The Skill** — `.claude/skills/flaky-triage/SKILL.md`

```markdown
---
name: flaky-triage
description: Triage a flaky test. Trigger when the user mentions a flaky, intermittent, or non-deterministic test and wants root-cause + a minimal fix.
---

# Flaky Triage

When asked to triage a flaky test:
1. Read the test and its fixtures. Identify shared state, timing, ordering, and network assumptions.
2. Classify the flake: timing / ordering / external-dependency / data.
3. Propose the SMALLEST fix that removes nondeterminism. No blanket `time.sleep`, no blanket retries.
4. Output: a one-line root cause, the diff, and how to reproduce the flake locally.
```

Docs: https://code.claude.com/docs/en/skills

**2. The subagent** — `.claude/agents/test-reviewer.md`

```markdown
---
name: test-reviewer
description: Reviews test code for determinism, isolation, and assertion quality. Use after writing or changing tests.
tools: Read, Grep, Glob
---

You are a senior test-automation reviewer. Given changed test files, check:
- Determinism (no real sleeps, no wall-clock/random without seeding)
- Isolation (no leaked global state between tests)
- Assertion quality (asserts behavior, not implementation detail)
Return a short bulleted report with file:line references. Do not edit files.
```

Note the read-only tool set — a reviewer that *can't* write is a safer reviewer. Docs: https://code.claude.com/docs/en/sub-agents

**3. The MCP server (1 tool)** — `mcp/server.py` using the official Python SDK's FastMCP:

```python
# pip install mcp
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("flaky-detector")

@mcp.tool()
def flaky_score(test_name: str, runs: int, failures: int) -> dict:
    """Score how flaky a test is from N runs and F failures."""
    rate = failures / runs if runs else 0.0
    verdict = "flaky" if 0 < rate < 1 else ("failing" if rate == 1 else "stable")
    return {"test": test_name, "fail_rate": round(rate, 3), "verdict": verdict}

if __name__ == "__main__":
    mcp.run()  # stdio transport
```

Register it with Claude Code (stdio server, `--` separates Claude's flags from the server command):

```bash
claude mcp add flaky-detector -- python /abs/path/to/mcp/server.py
claude mcp list        # confirm it's connected
```

Docs: https://code.claude.com/docs/en/mcp

**4. The hook gate** — `.claude/settings.json` blocks edits to a protected file:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/protect.sh"
          }
        ]
      }
    ]
  }
}
```

`.claude/hooks/protect.sh` (exit code **2** blocks the tool call; stderr is fed back to Claude):

```bash
#!/usr/bin/env bash
FILE=$(jq -r '.tool_input.file_path // empty')
if [[ "$FILE" == *"/golden/"* ]]; then
  echo "Blocked: golden/ files are frozen baselines — edit via the update script." >&2
  exit 2
fi
exit 0
```

Make it executable: `chmod +x .claude/hooks/protect.sh`. Docs: https://code.claude.com/docs/en/hooks

**5. The headless automation** — `automation/run.sh`:

```bash
#!/usr/bin/env bash
# CI-ready: run the reviewer subagent on the diff, fail the build on findings.
set -euo pipefail
claude -p "Use the test-reviewer agent on the currently staged test changes. \
If you find any determinism or isolation issue, end your reply with the token FAIL_GATE." \
  --output-format json \
  --allowedTools "Read,Grep,Glob,Agent" \
  | tee traces/review-run.json \
  | jq -r '.result' \
  | grep -q "FAIL_GATE" && { echo "Test review gate failed"; exit 1; } || echo "Review passed"
```

This is the same `claude -p` driver you'll formalize in Phase 4. Docs: https://code.claude.com/docs/en/agent-sdk/headless

### 🧪 LAB 10.1 — Ship the toolkit (≈ 3 h)

Build all five artifacts **against your own repo / domain** — do not copy the demo verbatim; the Skill and MCP tool should reflect a workflow *you* actually repeat.

Deliverable, committed and pushed to a **public** GitHub repo:

1. `.claude/skills/<name>/SKILL.md` — your custom Skill, with a real `description` trigger.
2. `.claude/agents/<name>.md` — your subagent, with an explicit `tools:` list.
3. `mcp/server.py` — a 1-tool MCP server you wrote; show the `claude mcp add` + `claude mcp list` output in the README.
4. `.claude/settings.json` + hook script — a gate that **demonstrably blocks** something (include a screenshot or transcript of the block firing).
5. `automation/run.sh` (or `agent.py` using `@anthropic-ai/claude-agent-sdk` / `claude-agent-sdk`) — one command that drives Claude headless.
6. `README.md` — one section per artifact: what it does, why, and the exact command to run it.

### 🧪 LAB 10.2 — Instrument and measure (≈ 1 h)

1. Pick **one real task** you'll do this week (a refactor, a triage, a fix).
2. Run it the naive way (hand-prompting). Capture: wall-clock + a token estimate.
3. `git stash`/reset, run it again using your toolkit. Capture a real trace:
   ```bash
   claude -p "<the task>" --output-format stream-json --verbose > traces/<task>.jsonl
   ```
4. Write `PRODUCTIVITY.md`: the before/after table with **real numbers** and an honest caveat about confounders (familiarity, caching, task variance).
5. Commit `traces/<task>.jsonl` and `PRODUCTIVITY.md`.

### ✅ Requirements checklist

- [ ] Public GitHub repo, dotfiles-style layout
- [ ] Artifact 1 — Skill present, valid frontmatter (`name`, `description`), triggers on a real phrase
- [ ] Artifact 2 — subagent present with scoped `tools:` list
- [ ] Artifact 3 — MCP server runs locally and registers via `claude mcp add`; one working tool
- [ ] Artifact 4 — hook in `settings.json` that actually blocks (exit 2 or `permissionDecision: "deny"`), with proof
- [ ] Artifact 5 — one headless/SDK command that drives Claude end-to-end
- [ ] Instrumentation — a real captured trace file + token numbers
- [ ] `PRODUCTIVITY.md` — before/after with honest caveats
- [ ] `README.md` — a stranger can clone and run each piece from your instructions alone

### 📊 Grading rubric (100 pts — pass at 85)

| Criterion | Pts | What earns full marks |
|---|---:|---|
| **Skill works** | 12 | Valid `SKILL.md`, fires on its trigger, does something useful |
| **Subagent works** | 12 | Scoped `tools:`, runs, returns a focused report |
| **MCP server works** | 16 | You built it, it registers (`claude mcp list` shows connected), the tool returns correct output |
| **Hook enforces a gate** | 16 | Blocks the targeted action; proof included (transcript/screenshot); doesn't break normal use |
| **Headless/SDK automation** | 12 | One command runs non-interactively, structured output, no manual steps |
| **Instrumentation = real trace** | 12 | A genuine captured trace file (not hand-written), with a token log |
| **README reproducible by a stranger** | 12 | Clear per-artifact run instructions; no missing setup; paths correct |
| **Honest productivity measurement** | 8 | Real numbers + stated method + named confounders. Fabricated/round-number-only = 0 |
| Total | **100** | Pass ≥ 85 |

Self-grade honestly in an `EVAL.md`, then have a peer (or the `test-reviewer` subagent!) sanity-check the reproducibility section.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Skill `description` too vague | Skill never auto-triggers | Make `description` name the trigger phrase and when to use it |
| Hook uses `exit 1` to block | Tool call proceeds anyway | Only **exit 2** (or JSON `permissionDecision: "deny"`) blocks in `PreToolUse` |
| MCP server registered with relative path | `claude mcp list` shows it failing/disconnected | Use an absolute path after `--`; test `python mcp/server.py` runs first |
| Headless run needs approvals | Command hangs waiting for input | Pass `--allowedTools "..."` (and `--permission-mode` if needed) so it runs unattended |
| Fabricated productivity numbers | Round, suspiciously huge deltas, no method | Measure for real, back-to-back, and write the caveat — graders reward honesty |
| Private repo or secrets committed | Stranger can't reproduce / leaked keys | Make it public, scrub `.env`, use `ANTHROPIC_API_KEY` from env only |

### ❓ Quiz

1. Which exit code from a `PreToolUse` hook **blocks** the tool call, and what happens to its stderr? *(Exit code `2`; stderr is fed back to Claude as the reason.)*
2. What's the exact shape of the command to register a local stdio MCP server? *(`claude mcp add <name> -- <command> [args]` — the `--` separates Claude's flags from the server command.)*
3. Why capture the trace with `--output-format json`/`stream-json` instead of copying scrollback? *(You get structured events plus a `usage` token block — machine-readable, the seed of a Phase 4 trace harness.)*
4. Why give the `test-reviewer` subagent only `Read, Grep, Glob`? *(Least privilege — a reviewer that can't write can't accidentally mutate the code it's judging.)*
5. What single line in `PRODUCTIVITY.md` most increases your rubric score, and why? *(The stated method + named confounders/caveat — honest measurement is graded above an impressive number.)*

### ✅ Checkpoint

**Capstone complete when:** a stranger can clone your **public** repo, follow the README, and independently (1) trigger your Skill, (2) run your subagent, (3) register and call your MCP tool, (4) watch your hook block the gated action, and (5) execute your headless automation — and your `traces/` directory contains a real captured trace backing the before/after numbers in `PRODUCTIVITY.md`. Then add the repo URL to `PORTFOLIO_LINKS.md`.

> **How to submit:** push the repo public on GitHub, then append a line to `PORTFOLIO_LINKS.md`:
> `- Agentic Toolkit — https://github.com/<you>/your-agentic-toolkit (Skill + subagent + MCP + hook + headless + trace)`
> This repo is your Phase 1 resume artifact. When someone asks "are you actually good with agentic tooling?" — you send the link.

---

## 🐛 Phase 1 Pitfalls Master List

| Pitfall | Symptom | Fix |
|---|---|---|
| Treating Claude Code like chat | You re-explain your repo every session | Put conventions in `CLAUDE.md`; package workflows as Skills |
| Skipping plan mode on non-trivial work | Agent edits the wrong thing, you burn tokens undoing it | Plan first (read-only), approve, then execute |
| One giant conversation for everything | Context fills, quality drops, cost climbs | Fan out to sub-agents; `/compact` or start fresh |
| Advisory rules where you need guarantees | "I told it to run tests" but it sometimes doesn't | Use a **hook** — hooks always fire; CLAUDE.md is advisory |
| Inventing MCP/flags from memory | Commands fail or silently misbehave | Confirm against the official docs for your installed version |
| No verification gate | "Looks done" ships broken code | Give the agent runnable success criteria (tests/lint), enforce with a Stop hook |
| Tool lock-in panic | "What if I switch tools?" | MCP servers, `SKILL.md` skills, and hook-style gates are portable — your investment carries over |

## ✅ Ready for Phase 2?

Check every box honestly. If any is "no," stay here.

- [ ] I can drive Claude Code through a real change using **plan mode → execute**
- [ ] My practice repo has a `CLAUDE.md` and at least one working **Skill** (`SKILL.md`)
- [ ] I have a custom **sub-agent** and have watched sub-agents run in parallel
- [ ] I built and connected my own **1-tool MCP server**
- [ ] I have a **hook** that runs my linter/tests automatically and blocks on failure
- [ ] I ran Claude **headless** (`claude -p`) and parsed its JSON output, and wrote a tiny **Agent SDK** script
- [ ] I shipped one feature **spec-first** with a verification gate
- [ ] I can name the standout feature of Codex CLI, Cursor, Gemini CLI, and Copilot CLI, and say what's portable across them
- [ ] My **Capstone toolkit** is on public GitHub with a reproducible README

All boxes checked? → **[Phase 2 — Manual Eval Craft](./phase-02-manual-eval-craft.md)**

Any unchecked? → re-do the relevant module. The rest of the bootcamp assumes you build *with* these tools, not around them.

---

## 📚 Resources for this phase

### Official Anthropic docs (your primary source — keep these open)
- **Claude Code docs (home)** — https://code.claude.com/docs
- **Best practices for agentic coding** — https://code.claude.com/docs/en/best-practices
- **Memory (`CLAUDE.md`)** — https://code.claude.com/docs/en/memory
- **Agent Skills (`SKILL.md`)** — https://code.claude.com/docs/en/skills
- **Sub-agents** — https://code.claude.com/docs/en/sub-agents
- **MCP in Claude Code** — https://code.claude.com/docs/en/mcp
- **Hooks** — https://code.claude.com/docs/en/hooks
- **Headless mode** — https://code.claude.com/docs/en/headless · **Agent SDK** — https://code.claude.com/docs/en/agent-sdk/overview

### Engineering essays (the "why")
- **Effective context engineering for AI agents** — https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- **Building effective agents** — https://www.anthropic.com/engineering/building-effective-agents
- **Equipping agents for the real world with Agent Skills** — https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- **Introduction to agentic coding** (Claude Code blog) — the "what changed and why" primer for this whole phase — https://claude.com/blog/introduction-to-agentic-coding

### Model Context Protocol
- **MCP home + spec** — https://modelcontextprotocol.io · https://modelcontextprotocol.io/specification/2025-11-25
- **MCP Inspector (test your server)** — https://modelcontextprotocol.io/docs/tools/inspector

### Free courses (hands-on, high-signal)
- **Claude Code: A Highly Agentic Coding Assistant** (DeepLearning.AI) — https://www.deeplearning.ai/courses/claude-code-a-highly-agentic-coding-assistant
- **Spec-Driven Development with Coding Agents** (DeepLearning.AI) — https://www.deeplearning.ai/courses/spec-driven-development-with-coding-agents
- **Anthropic Academy** — https://www.anthropic.com/learn
- **Anthropic Skilljar — Claude Code 101** — https://anthropic.skilljar.com/claude-code-101 · **Introduction to Agent Skills** — https://anthropic.skilljar.com/introduction-to-agent-skills · **Introduction to Subagents** — https://anthropic.skilljar.com/introduction-to-subagents

### Landscape & community
- **Coding-agent benchmarks/comparison** — https://artificialanalysis.ai/agents/coding
- **Awesome Claude Code** (skills, hooks, commands) — https://github.com/hesreallyhim/awesome-claude-code

> ⚠️ Agentic tooling moves fast. Doc URLs and exact flags can change between versions — when a command doesn't behave as written, check the official docs for *your* installed version. Treat 2026-dated landscape claims as "as of writing."

---

## 👨‍🏫 Instructor notes (cohort / video delivery)

- **The mental-model hook:** "You already operate CI, fixtures, and test harnesses. An agentic toolchain is the same discipline — memory is your config, skills are your shared libraries, hooks are your pre-commit gates, sub-agents are your parallel runners."
- **Demo live, fail live.** Show a plan-mode catch (the agent was about to do the wrong thing) and a hook blocking a bad edit. Don't cherry-pick.
- **Do not skip:** Module 3 (Skills/memory) and Module 5 (MCP) — every later phase leans on them.
- **Tie forward constantly:** each feature here returns in Phases 4–7 as something to *test*. Say so out loud; it's what makes this phase more than a tools tutorial.

---

**Phase 1 complete. You're an AI-native engineer now — time to point that rigor at measuring quality.**

→ [Phase 2 — Manual Eval Craft](./phase-02-manual-eval-craft.md)
