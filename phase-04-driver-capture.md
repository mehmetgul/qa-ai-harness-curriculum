# Phase 4 — Agent Driver & Capture

> **Bootcamp Phase 4** · 4–5 weeks · ~45 hours · 13 modules + capstone
> **Prereq:** Phase 3 complete (you have an Inspect AI eval suite running in CI)

---

## 👋 Welcome to Phase 4

So far you've tested **language models**. Now you're going to test **agents**.

The difference matters. A language model is a function: messages in,
tokens out. An agent is a loop: messages → tool call → tool result →
messages → tool call → final answer, possibly across dozens of turns,
with memory, with branches.

Phase 4 is the "instrument the system under test" phase. Test-automation
engineers know this drill: before you can write Selenium tests, you need
to be able to drive the browser. Before you can write Playwright tests,
you need Playwright. Before you can write **harness tests for an agent**
(Phase 5), you need a **driver** — a Python class that can start an
agent, send it a task, capture every tool call and intermediate message,
and return a structured trace.

This phase builds that driver for **Copilot CLI** (with caveman as the
treatment arm). The same patterns work for Claude Code, Cursor, custom
agents, etc.

### 🎯 What you'll be able to do at the end of this phase

- Drive a CLI-based agent (Copilot CLI) from Python with deterministic
  start/send/wait/capture/stop semantics
- Parse an agent's session/log artifacts into structured `Trace` events
  (user-turn / assistant-turn / tool-call / tool-result / token-usage)
- Build a reusable `AgentDriver` abstraction that supports multiple agent
  backends (subprocess CLI, SDK, HTTP API) behind one interface
- Replay a captured trace deterministically — the agent equivalent of a
  recorded HTTP fixture
- Run multi-turn conversation evals where each turn is scored separately
- Isolate the agent's filesystem / shell environment so two parallel runs
  can't interfere
- Reason about flakiness sources unique to agents (tool race conditions,
  context-window saturation, hidden retries)

### ⏱️ Time budget

| Modules | Hours |
|---|---|
| Module 1 — Agent vs LLM: what changes for QA | 1.5 h |
| Module 2 — Anatomy of an agent session (Copilot CLI deep-dive) | 3 h |
| Module 3 — Subprocess driving 101 (PTY, stdin/stdout, signals) | 4 h |
| Module 4 — SDK-style drivers (Anthropic & OpenAI Agents) | 3 h |
| Module 5 — Capturing traces: from logs to events | 4 h |
| Module 6 — Build the `AgentDriver` class | 4 h |
| Module 7 — Deterministic replay | 3 h |
| Module 8 — Environment isolation & fixtures | 2 h |
| Module 9 — Multi-turn conversation evals | 2.5 h |
| Module 10 — Testing MCP servers & tool contracts | 3 h |
| Module 11 — Standards-based capture: OpenTelemetry GenAI | 3 h |
| Module 12 — Score the answer, not the monologue | 2 h |
| Module 13 — Benchmark successors & the SQL example | 2 h |
| **Capstone — Reusable agent driver library** | 8 h |
| **Total** | **45 h** |

### 🧰 What to have open while learning

- **Copilot CLI — the agentic one.** Install with `npm install -g @github/copilot`, then
  run `copilot` and authenticate. Same tool you met in Phase 1 Module 9.
- Your `caveman.instructions.md` from way back at install — it's the
  treatment we'll measure
- `~/.copilot/` — where the agent keeps its session state
- Python 3.12 + your Phase 3 venv
- `examples/three-arm-eval/` (in this repo) if you want to re-read how the arm
  structure is wired before you drive it against a real agent

### 💰 API cost budget for this phase

| Item | Est. cost |
|---|---|
| Module 3 — subprocess experiments (free, just runs Copilot CLI) | $0 (counts against your Copilot subscription) |
| Module 4 — direct SDK calls with simple tools | ~$2 |
| Module 6 — driving end-to-end | ~$5 |
| Module 9 — multi-turn evals (10 cases × 4 turns × 2 models) | ~$5 |
| Capstone full driver runs | ~$8 |
| **Total Phase 4** | **~$20** |

> **Heads up:** Copilot CLI usage in this phase counts against your
> Copilot subscription's monthly cap, not your OpenAI/Anthropic billing.
> Watch your GitHub usage page. (A flat subscription is also *why* this phase targets
> Copilot: 900 metered agentic runs on a per-token API would eat the whole bootcamp
> budget by themselves.)

### ⚠️ Two different products are both called "Copilot CLI"

This trips people up constantly, and it will silently waste a day of your life, so read
this before you install anything.

| | `gh copilot` (the old `gh` extension) | `copilot` (what this phase targets) |
|---|---|---|
| Install | `gh extension install github/gh-copilot` | `npm install -g @github/copilot` |
| Shape | **One-shot.** `gh copilot suggest -t shell "..."` returns *a suggested command* and exits | **Agentic.** Runs a loop: reads files, edits, runs commands, decides what to do next |
| Trajectory | None. One request, one answer | A real multi-step trajectory — the thing this phase exists to capture |
| Useful here? | **No** | **Yes** |

Everything in Phases 4 and 5 — trajectory scoring, turn counts, tool sequences, excess
turns — needs an agent that *loops*. `gh copilot suggest` has no loop, no tool calls,
and no session to capture. If you point this phase's driver at it, you will build a
beautiful six-layer harness around a system that has nothing for it to measure.

**Module 1's first lab makes you prove you're on the right one** before you build
anything on top of it.

---

## Module 1 — Agent vs LLM: What Changes for QA (~1.5 h)

> 🎥 *Video module — recommended length: 15 min*

### 🪝 The hook

Ask Copilot CLI to **"add a unit test for the `parse_url` function"**.

Watch what happens:
1. It opens the file.
2. It reads the function signature.
3. It greps for existing test patterns.
4. It writes a test file.
5. It runs the tests.
6. The tests fail.
7. It edits the test.
8. It runs again. Pass.
9. It tells you "done."

**That entire flow is the system under test.** Not just step 1's tokens.
Not just step 4's tokens. The whole loop — its decisions, its tool calls,
its recovery from failure, the *trajectory*.

Phase 2 testing only the final answer. That's like testing Selenium by
only looking at the final HTML, ignoring whether 50 backend calls
happened along the way.

### 🧠 The 60-second answer — agent ≠ LLM

| Dimension | LLM | Agent |
|---|---|---|
| **Turns** | 1 (input → output) | Many (input → tool → result → ... → final) |
| **Inputs** | Just the prompt | Prompt + environment (files, terminal, network) |
| **Outputs** | Text | Text + side effects (file edits, commits, API calls) |
| **Error modes** | Wrong text | Wrong text + wrong actions + infinite loops + tool failures |
| **Metrics that matter** | Pass-rate, cost, latency | All of the above **+** turn count, tool-call count, side-effect correctness, recovery rate |
| **Reproducibility** | Re-run gives same-ish output | Re-run can take a completely different path |
| **Test instrumentation** | Just the API call | The whole environment + transcript |

### 🧠 Deep dive — the four new failure modes

LLMs fail by saying wrong things. Agents fail by **doing** wrong things.
Four classes that don't exist in plain LLM evals:

1. **Tool misuse** — agent called the wrong tool, with wrong args, or
   ignored a needed tool. *Test:* did it use the expected tool sequence?
2. **Trajectory bloat** — agent took 30 turns to do a 5-turn job. *Test:*
   turn count vs. an upper bound.
3. **Recovery failure** — first attempt failed; agent didn't notice or
   gave up. *Test:* after a planted failure, did it succeed?
4. **Stop-condition failure** — agent says "done" before the task is done,
   OR keeps going after it's done. *Test:* did the final state match
   the goal?

Phase 5's harness will measure all four. Phase 4 builds the instrument
that *captures* the data those measurements need.

### 🧪 LAB 1.0 — Prove your SUT is actually agentic (10 min) — DO THIS BEFORE ANYTHING ELSE

Everything in Phases 4 and 5 rests on three assumptions about your agent. This lab
checks all three in ten minutes. The alternative is discovering one of them is false in
Phase 5 Module 8, after you've built six layers and spent the budget.

In a scratch git repo, give your agent a task that **cannot** be done in one step:

> "Read every .py file in this directory, count the total number of functions, and
> write the number to COUNT.txt"

Answer three questions in `phase-4/lab-1-0-sut-check.md`, each with evidence:

1. **Does it loop?** Multiple turns, more than one tool (a read, *then* a write)? If it
   printed one suggested command and exited, you're on the old `gh copilot` extension —
   see the comparison table at the top of this phase and install the other one.
2. **Is there a trajectory to capture?** Look in `~/.copilot/`. Find the artifact that
   records what it did — DB, JSONL, log, whatever it is — and write down the exact path
   and format. **That is what Module 2 parses.** If it differs from what Module 2
   describes, believe what you found: this product moves faster than this curriculum.
3. **Does instruction injection take?** Drop a file saying `Always begin your reply with
   the word BANANA.` where your agent reads custom instructions, re-run, and watch for
   BANANA. Then delete it and confirm BANANA *leaves*. **This is the mechanism the whole
   Phase 5 experiment depends on** — the treatment arm is literally "caveman instructions
   loaded" vs "not loaded". Both directions matter: if BANANA appears but won't leave,
   your control arm is contaminated and your measured effect will be zero no matter what
   caveman does.

✅ **Checkpoint:** `phase-4/lab-1-0-sut-check.md` committed, containing a trajectory with
≥2 tool calls, a session-artifact path you have actually opened, and a BANANA you made
appear *and* disappear on demand.

If any answer is "no", **stop and fix your substrate before continuing.** A harness
pointed at the wrong kind of system still produces numbers, and you will still publish
them. That is the failure this whole bootcamp exists to prevent — and the cheapest place
to catch it is here, on day one, for free.

### 🧪 LAB 1.1 — Watch a real agent's trajectory

Do the following manually (just to feel it):

1. In a sandbox repo, ask Copilot CLI to do a small task, e.g., *"Find
   all TODO comments in the codebase and write a summary."*
2. **Count every turn.** A "turn" is one assistant message (often with
   one tool call). 
3. **List every tool the agent used** (grep, read_file, bash, etc.).
4. **Note any recovery.** Did anything fail mid-way? How did the agent
   notice / fix it?
5. Compare with a teammate (or yourself the next day with a different
   task framing). Are the trajectories the same? Different?

Commit `phase-4/lab-1-1-trajectory.md` with:
- The task you asked
- A turn-by-turn log (1 line per turn)
- The tool sequence as a string (e.g., `read → grep → read → write → bash`)
- A note on what would have to be true for two runs to be "equivalent"

This is the qualitative warm-up. Phase 4 is about doing it
programmatically.

### ❓ Quiz

1. Name three things an agent has that an LLM doesn't.
2. Name the four new failure modes of agents (vs. LLMs).
3. Why isn't "final answer correct" a sufficient test for an agent?
4. What's a "trajectory" and why is it a first-class metric for agent QA?

✅ **Checkpoint:** lab 1.1 committed → Module 2.

---

## Module 2 — Anatomy of an Agent Session (Copilot CLI Deep-Dive) (~3 h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

Every agent stores its work somewhere. If you find that storage, you don't
have to drive the agent from scratch — you can drive it through the front
door and **read its history through the back door**.

For Copilot CLI, that storage is `~/.copilot/session-store.db`. By the end
of this module you'll know every table, every event type, and you'll have
a working `read_session(session_id)` function that returns a structured
`Trace`.

### 🧠 The 60-second answer — three places to look

| Source | What it contains | Best for |
|---|---|---|
| **`~/.copilot/session-store.db`** (SQLite) | All sessions, turns, events, tool calls, attachments, file edits | Post-hoc analysis; offline replay |
| **`~/.copilot/logs/`** (text) | stdout-style transcripts | Debugging a specific run |
| **stdout of the CLI itself** | Live progress | Streaming UI, real-time gates |

For Phase 4 we use **all three** — DB for post-hoc capture, stdout for live
driving.

### 🧠 Deep dive — Copilot CLI's session DB schema

> ⚠️ **Verify this against YOUR install before you write a line of parser.**
>
> ```bash
> ls ~/.copilot/
> sqlite3 ~/.copilot/session-store.db ".schema"     # if the DB is there
> ```
>
> This is an **undocumented internal store of a fast-moving product**, not a public API
> with compatibility guarantees. The table and column names below are what one version
> looked like. Yours may differ; the store may have moved, been renamed, or changed
> format entirely. **If what you see disagrees with this table, the product is right and
> this page is wrong** — parse what you actually have.
>
> That is not a disclaimer, it's the lesson. Module 11 is the punchline: this whole
> vendor-specific-parser approach is the `By.XPATH` of agent testing — it works, and it
> breaks whenever the vendor reorganises. You write this parser once, by hand, so you
> understand exactly what OpenTelemetry's `gen_ai.*` semantic conventions are buying you
> when you throw it away.

Tables you'll touch (as observed in one version — check yours):

| Table | Rows mean | Key columns |
|---|---|---|
| `sessions` | One agent invocation | id, cwd, repository, branch, agent_name, created_at |
| `turns` | One user-message-and-response pair | session_id, turn_index, user_message, assistant_response, timestamp |
| `events` | Fine-grained: every assistant message, every tool call, every result | session_id, type, timestamp, tool_start_name, tool_complete_call_id, tool_complete_result_content, usage_input_tokens, usage_output_tokens |
| `tool_requests` | Tool calls with full args JSON | session_id, tool_call_id, name, arguments_json |
| `session_files` | Files the agent touched (edit/create) | session_id, file_path, tool_name, turn_index, first_seen_at |
| `session_refs` | PR/issue/commit references mentioned | session_id, ref_type, ref_value, turn_index, created_at |
| `attachments` | Inputs the user attached | session_id, display_name, path, type |
| `checkpoints` | Mid-session summaries | session_id, checkpoint_number, title, overview |

**Event types you'll see in `events.type`:**
- `user.message`
- `assistant.message`
- `tool.execution_start`
- `tool.execution_complete`
- `usage` (token accounting, sometimes embedded in assistant events)

### 🎥 DEMO — read your last session as structured Trace

```python
# phase-4/demos/read_session.py
"""Read a Copilot CLI session into a structured Trace."""
from dataclasses import dataclass, field
from pathlib import Path
import sqlite3
from typing import Any

DB = Path.home() / ".copilot" / "session-store.db"

@dataclass
class Event:
    timestamp: str
    type: str
    role: str | None = None
    content: str | None = None
    tool_name: str | None = None
    tool_args: dict | None = None
    tool_result: str | None = None
    tokens_in: int | None = None
    tokens_out: int | None = None
    model: str | None = None

@dataclass
class Trace:
    session_id: str
    cwd: str | None
    agent_name: str | None
    repository: str | None
    branch: str | None
    created_at: str | None
    events: list[Event] = field(default_factory=list)

    @property
    def turn_count(self) -> int:
        return sum(1 for e in self.events if e.type == "assistant.message")

    @property
    def tool_calls(self) -> list[Event]:
        return [e for e in self.events if e.type == "tool.execution_start"]

    @property
    def tool_sequence(self) -> str:
        return " → ".join(e.tool_name or "?" for e in self.tool_calls)

    @property
    def total_tokens_in(self) -> int:
        return sum(e.tokens_in or 0 for e in self.events)

    @property
    def total_tokens_out(self) -> int:
        return sum(e.tokens_out or 0 for e in self.events)

def latest_session_id(con) -> str:
    row = con.execute("SELECT id FROM sessions ORDER BY created_at DESC LIMIT 1").fetchone()
    return row[0] if row else None

def read_session(session_id: str) -> Trace:
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    s = con.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
    if not s: raise ValueError(f"no session {session_id}")
    trace = Trace(
        session_id=session_id,
        cwd=s["cwd"], agent_name=s["agent_name"],
        repository=s["repository"], branch=s["branch"],
        created_at=s["created_at"],
    )
    for r in con.execute("""
        SELECT timestamp, type, user_content, assistant_content,
               tool_start_name, tool_complete_result_content,
               usage_input_tokens, usage_output_tokens, usage_model
        FROM events
        WHERE session_id = ?
        ORDER BY timestamp
    """, (session_id,)):
        ev = Event(
            timestamp=r["timestamp"],
            type=r["type"],
            content=r["user_content"] or r["assistant_content"],
            role="user" if r["type"] == "user.message" else
                  ("assistant" if r["type"] == "assistant.message" else None),
            tool_name=r["tool_start_name"],
            tool_result=r["tool_complete_result_content"],
            tokens_in=r["usage_input_tokens"],
            tokens_out=r["usage_output_tokens"],
            model=r["usage_model"],
        )
        # join tool args from tool_requests
        if ev.type == "tool.execution_start":
            args_row = con.execute(
                "SELECT arguments_json FROM tool_requests WHERE session_id=? AND name=? ORDER BY rowid DESC LIMIT 1",
                (session_id, ev.tool_name),
            ).fetchone()
            if args_row:
                import json
                try: ev.tool_args = json.loads(args_row["arguments_json"])
                except Exception: ev.tool_args = {"_raw": args_row["arguments_json"][:200]}
        trace.events.append(ev)
    return trace


if __name__ == "__main__":
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    sid = latest_session_id(con)
    print(f"Latest session: {sid}")
    t = read_session(sid)
    print(f"Turn count: {t.turn_count}")
    print(f"Tool sequence: {t.tool_sequence}")
    print(f"Tokens in/out: {t.total_tokens_in} / {t.total_tokens_out}")
    print(f"First 5 events:")
    for e in t.events[:5]:
        print(f"  [{e.timestamp}] {e.type} {e.tool_name or e.role or ''}")
```

Run it: `python phase-4/demos/read_session.py`

✅ **You should see:**
- A session ID
- A turn count > 0
- A tool sequence string (`bash → read → grep → write` etc.)
- Token totals
- A timestamped list of the first 5 events

### 🧪 LAB 2.1 — Profile your last 10 Copilot sessions

Use `read_session` plus a loop over `sessions ORDER BY created_at DESC LIMIT 10`.
Compute, for each session:
- Task summary (first user message, truncated)
- Turn count
- Tool sequence
- Token totals
- Time-to-complete (last - first event)

Save as `phase-4/lab-2-1-profile.md` with a table. **Look at the spread.**
You'll see real agent flakiness: same kind of task taking 4 turns one day,
17 the next.

This is what your harness will quantify in Phase 5.

### 🧪 LAB 2.2 — Build a session inspector

Wrap `read_session` into a tiny CLI:

```bash
python phase-4/inspect_session.py --latest
python phase-4/inspect_session.py --id <session_id>
python phase-4/inspect_session.py --grep "ImportError"   # find sessions where a tool result contained this
```

Three flags. Real engineers will use it. Add to your repo.

### 🐛 Common mistakes in Module 2

| Mistake | Symptom | Fix |
|---|---|---|
| Opening the DB in read-write mode | Locks Copilot CLI out while you query | Always `file:...?mode=ro` |
| Assuming schema is frozen | Copilot CLI version updates change columns | Pin Copilot CLI version; check schema on startup |
| Reading turn-level only | Misses tool calls between turns | Read `events`, not just `turns` |
| Treating events as messages | Some events are usage-only, no content | Type-dispatch as in the demo |
| Concatenating tool results into prompts | Massive context blowup | Use IDs to link; render lazily |

### ❓ Quiz

1. What are the three places an agent stores its work, and what's each good for?
2. Name the four most important columns in the `events` table.
3. What's the difference between `turns` and `events`?
4. Why must you open the DB in read-only mode while Copilot CLI may be running?
5. If you wanted to know "what was the model's last tool call before it stopped?", which table(s) do you join?

✅ **Checkpoint:** labs 2.1 + 2.2 committed → Module 3.

---

## Module 3 — Subprocess Driving 101 (~4 h)

> 🎥 *Video module — recommended length: 30 min*

### 🪝 The hook

Most agents are CLIs. Most CLIs are subprocesses. Most testers have never
written a Python subprocess driver before. By the end of this module you
can spawn Copilot CLI, send it a prompt, wait for it to finish, capture
its stdout, kill it cleanly on timeout, and do all of that from a pytest
test.

### 🧠 The 60-second answer — five primitives

| Primitive | What you'll use it for | Library |
|---|---|---|
| `subprocess.Popen` | Spawn the process, attach to its pipes | stdlib |
| `select` / `selectors` | Wait for output without blocking forever | stdlib |
| `pty.openpty` | Drive interactive CLIs that detect a TTY | stdlib (Unix only) |
| `signal.SIGTERM` / `SIGKILL` | Clean shutdown / hard kill on timeout | stdlib |
| `pexpect` | Convenience wrapper for "send line, wait for prompt" interactions | `pip install pexpect` |

For Copilot CLI: it takes a prompt non-interactively (check `copilot --help` for your
version's exact flag — this product moves fast), which is the *easy* mode. Some agents
only expose an interactive REPL — that's the *PTY* mode. Phase 4 covers both.

> Don't confuse "one-shot invocation" with "one-shot agent". You hand the agentic
> `copilot` a single prompt and it still runs a full multi-step loop before exiting —
> which is exactly what you want: a complete trajectory per invocation, no REPL to
> babysit. The old `gh copilot suggest` was one-shot in the other sense: one prompt,
> one suggested command, no loop, nothing to capture. See the comparison at the top of
> this phase.

### 🧠 Deep dive — why PTY matters

CLIs check `isatty(fd)` to decide whether to print color codes, draw
progress bars, and accept multi-line input. If you wire them to a plain
pipe, they may behave differently than they do in your terminal —
different output format, refusal to start an interactive prompt, hidden
flushing.

`pty.openpty()` gives the child process a pseudo-terminal so it *thinks*
it's connected to a real shell. You drive it through the PTY's master
side. This is exactly what `expect`, `tmux`, and `screen` do under the
hood.

For Copilot CLI's one-shot mode, you don't need PTY. For its interactive
REPL or for Claude Code-style agents, you do.

### 🎥 DEMO — non-interactive one-shot driver

```python
# phase-4/demos/oneshot.py
"""Drive Copilot CLI in one-shot mode."""
import subprocess
import time
from dataclasses import dataclass

@dataclass
class RunResult:
    returncode: int
    stdout: str
    stderr: str
    duration_s: float
    timed_out: bool

def run_copilot(prompt: str, cwd: str | None = None,
                timeout_s: float = 120.0) -> RunResult:
    t0 = time.time()
    try:
        cp = subprocess.run(
            ["gh", "copilot", "suggest", "-t", "shell", prompt],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
        return RunResult(cp.returncode, cp.stdout, cp.stderr,
                         time.time() - t0, timed_out=False)
    except subprocess.TimeoutExpired as e:
        return RunResult(-1, e.stdout or "", e.stderr or "",
                         time.time() - t0, timed_out=True)

if __name__ == "__main__":
    r = run_copilot("list all python files in current directory")
    print(f"exit={r.returncode} timed_out={r.timed_out} duration={r.duration_s:.1f}s")
    print("--- stdout ---")
    print(r.stdout[:500])
    print("--- stderr ---")
    print(r.stderr[:500])
```

Run it. ✅ **You should see** a successful exit code, a duration of a
few seconds, and Copilot CLI's suggested shell command in stdout.

### 🎥 DEMO — interactive driver with PTY (advanced)

```python
# phase-4/demos/pty_driver.py
"""Drive an interactive agent CLI via PTY."""
import os
import pty
import select
import subprocess
import time

def drive_interactive(cmd: list[str], inputs: list[tuple[float, str]],
                      idle_timeout_s: float = 5.0,
                      hard_timeout_s: float = 120.0) -> dict:
    """Spawn cmd in a PTY. Send each (delay, text) input after `delay`s
    from the previous input. Capture all output. Stop when output is idle
    for idle_timeout_s, or hard_timeout_s passes."""
    primary, secondary = pty.openpty()
    proc = subprocess.Popen(cmd, stdin=secondary, stdout=secondary, stderr=secondary,
                             preexec_fn=os.setsid, close_fds=True)
    os.close(secondary)
    output = []
    t_start = time.time()
    last_output_at = time.time()
    input_queue = list(inputs)
    last_input_at = time.time()
    try:
        while True:
            # Time-based input sending
            if input_queue:
                delay, text = input_queue[0]
                if time.time() - last_input_at >= delay:
                    os.write(primary, text.encode() if text.endswith("\n") else (text + "\n").encode())
                    input_queue.pop(0)
                    last_input_at = time.time()
            # Read available output
            r, _, _ = select.select([primary], [], [], 0.1)
            if primary in r:
                try:
                    chunk = os.read(primary, 4096)
                    if chunk:
                        output.append(chunk.decode("utf-8", errors="replace"))
                        last_output_at = time.time()
                    else:
                        break  # EOF
                except OSError:
                    break  # PTY closed
            if proc.poll() is not None:
                break
            if time.time() - last_output_at > idle_timeout_s and not input_queue:
                break
            if time.time() - t_start > hard_timeout_s:
                os.killpg(os.getpgid(proc.pid), 15)  # SIGTERM
                time.sleep(1)
                if proc.poll() is None: os.killpg(os.getpgid(proc.pid), 9)  # SIGKILL
                return {"timed_out": True, "output": "".join(output), "duration_s": time.time() - t_start}
    finally:
        os.close(primary)
        try: proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            os.killpg(os.getpgid(proc.pid), 9)
            proc.wait()
    return {
        "timed_out": False,
        "returncode": proc.returncode,
        "output": "".join(output),
        "duration_s": time.time() - t_start,
    }

if __name__ == "__main__":
    # Drive a fake "interactive REPL" — replace with your agent CLI of choice.
    r = drive_interactive(
        cmd=["python", "-c", "print('READY'); s = input(); print(f'You said: {s}')"],
        inputs=[(0.5, "hello world")],
        idle_timeout_s=2,
        hard_timeout_s=10,
    )
    print(r)
```

This same pattern works for Claude Code, OpenAI's Codex-style CLIs, any
REPL-style agent. The contract is: open PTY, send inputs at controlled
times, read until idle.

### 🧪 LAB 3.1 — Wrap Copilot CLI one-shot in a clean function

Create `phase-4/driver/copilot_oneshot.py` exporting:

```python
def run_copilot_task(
    prompt: str,
    cwd: str,
    timeout_s: float = 180,
    env_overrides: dict | None = None,
) -> RunResult: ...
```

Requirements:
- Captures both stdout and stderr separately
- Records duration
- Returns `timed_out=True` not an exception
- Logs the actual command + cwd + duration to a file for debugging

Add a pytest test in `phase-4/tests/test_copilot_oneshot.py` that runs
a trivial task ("echo hello") in a tempdir and asserts the run completed
in <60s.

### 🧪 LAB 3.2 — Implement timeout + clean kill

Modify your driver to:
- Use a `hard_timeout_s` (default 180s)
- On timeout, send SIGTERM, wait 5s, then SIGKILL
- Ensure no orphan processes remain after the call returns

Test it: run a task you know will time out (e.g., "wait 30 minutes then
output hello"). Verify the test returns in ~5-10s with `timed_out=True`,
and that no Copilot CLI process lingers (use `ps aux | grep copilot`).

Commit `phase-4/lab-3-2-timeout.md` with your verification logs.

### 🐛 Common mistakes in Module 3

| Mistake | Symptom | Fix |
|---|---|---|
| `subprocess.run(... shell=True)` with user input in prompt | Shell injection bug | Pass args as list, never `shell=True` for untrusted input |
| No timeout | Test hangs forever on flaky agent | Always set `timeout_s` |
| Killing only the child PID | Subprocesses of Copilot CLI leak | Use `os.setsid` + `os.killpg` for full process group |
| Capturing output as bytes by accident | Decode errors crash the test | Always `text=True` or decode with `errors="replace"` |
| Forgetting `cwd` | Agent runs in your home dir, scribbles all over it | Always run in a tempdir for tests |
| PTY without `os.close(secondary)` | Hang or deadlock | Close child side after Popen |

### ❓ Quiz

1. What's the difference between one-shot and interactive driving, and why do CLIs sometimes behave differently in pipe vs. PTY?
2. What's the canonical pattern for "kill the process and its children cleanly on timeout"?
3. Why is `subprocess.run(..., shell=True)` dangerous with user-controlled input?
4. Why must you pass `cwd` explicitly when driving an agent in tests?
5. What does `select.select([primary], [], [], 0.1)` do in the PTY demo?

✅ **Checkpoint:** labs 3.1 + 3.2 committed → Module 4.

---

## Module 4 — SDK-Style Drivers (~3 h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

Driving a CLI works. It's also slow, fragile, and a pain in CI. If your
agent is *also* available as a Python SDK (Anthropic agents, OpenAI
Agents SDK, custom HTTP API), you can drive it directly. **In Phase 5
you'll often want both** — CLI for reality-checking, SDK for fast/cheap
inner-loop testing.

This module gives you the SDK driver pattern so you can swap between
backends behind a single interface.

### 🧠 The 60-second answer — three SDK drivers, one interface

```python
# Sketch — the shape of the protocol and who implements it. Bodies come later.
class AgentDriver(Protocol):
    def run(self, task: str, cwd: str, timeout_s: float) -> Trace: ...

# Implementations:
class CopilotCLIDriver:   # drives the Copilot CLI agent as a subprocess
class AnthropicSDKDriver: # uses anthropic client + tool defs
class OpenAIAgentsDriver: # uses openai-agents SDK
class HTTPDriver:         # for custom in-house agents
```

Your harness in Phase 5 will use this protocol. You can swap backends in
2 lines.

### 🧠 Deep dive — SDK-style driving with Anthropic

The Anthropic SDK supports tool use natively. You define tools, the model
calls them, you execute them, you feed results back, repeat until the
model returns a stop reason. That loop **is** an agent. Driving it is
straightforward:

```python
# phase-4/demos/anthropic_agent.py
import anthropic
import json
import subprocess
from pathlib import Path

client = anthropic.Anthropic()

TOOLS = [
    {
        "name": "read_file",
        "description": "Read a file from the working directory.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    },
    {
        "name": "run_bash",
        "description": "Run a bash command. Returns stdout + stderr.",
        "input_schema": {
            "type": "object",
            "properties": {"cmd": {"type": "string"}},
            "required": ["cmd"],
        },
    },
]

def exec_tool(name: str, args: dict, cwd: Path) -> str:
    if name == "read_file":
        try:
            return (cwd / args["path"]).read_text()
        except Exception as e:
            return f"ERROR: {e}"
    if name == "run_bash":
        try:
            cp = subprocess.run(["bash", "-c", args["cmd"]], cwd=cwd,
                                 capture_output=True, text=True, timeout=30)
            return f"STDOUT:\n{cp.stdout}\nSTDERR:\n{cp.stderr}\nEXIT: {cp.returncode}"
        except subprocess.TimeoutExpired:
            return "ERROR: command timed out"
    return f"ERROR: unknown tool {name}"

def run_anthropic_agent(task: str, cwd: Path, max_turns: int = 20) -> list[dict]:
    """Run an Anthropic-driven agent until stop_reason='end_turn' or max_turns."""
    events = []
    messages = [{"role": "user", "content": task}]
    for turn in range(max_turns):
        resp = client.messages.create(
            model="claude-sonnet-5",
            max_tokens=4096,
            tools=TOOLS,
            messages=messages,
        )
        events.append({"type": "assistant", "content": resp.content,
                       "stop_reason": resp.stop_reason,
                       "tokens_in": resp.usage.input_tokens,
                       "tokens_out": resp.usage.output_tokens})
        if resp.stop_reason == "end_turn":
            break
        if resp.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": resp.content})
            tool_results = []
            for block in resp.content:
                if block.type == "tool_use":
                    result = exec_tool(block.name, block.input, cwd)
                    events.append({"type": "tool", "name": block.name,
                                   "input": block.input, "result": result[:200]})
                    tool_results.append({"type": "tool_result", "tool_use_id": block.id,
                                          "content": result})
            messages.append({"role": "user", "content": tool_results})
        else:
            break  # max_tokens, etc.
    return events
```

Test it: drop into a tempdir with a sample repo, ask `"List the Python
files and tell me which are tests."`. Watch the events log.

✅ **You should see** ~3-5 events: assistant calls `run_bash`, tool returns
file list, assistant analyzes and replies, stops.

### 🧠 Deep dive — why two drivers, not one

| Driver | Best for |
|---|---|
| **CLI driver** | Measuring the *real product* (caveman + Copilot CLI as users experience it) |
| **SDK driver** | Fast iteration, deterministic tooling, cheap parallelism |

Many Phase 5 harness experiments will run the *SDK driver* as a cheap
proxy for early debugging, then validate the final claim with the *CLI
driver*. Both should expose the same `Trace` shape so swaps are trivial.

### 🧪 LAB 4.1 — Build an `AnthropicSDKDriver`

Wrap the demo into a class implementing the `AgentDriver` protocol:

```python
class AnthropicSDKDriver:
    def __init__(self, model: str, tools: list[dict], system: str = ""):
        ...
    def run(self, task: str, cwd: str, timeout_s: float = 180) -> Trace:
        ...
```

Where `Trace` is the dataclass you built in Module 2 (or a compatible one).
Translate Anthropic's event shape into your `Event` shape.

Add a smoke test that runs the driver on 1 simple task in a tempdir.

### 🧪 LAB 4.2 — Compare CLI vs SDK on the same task

Pick 3 simple tasks. Run each through both `CopilotCLIDriver` and your
`AnthropicSDKDriver`. Compare:
- Turn count
- Tool sequence
- Final outcome (did the task complete? was the file created?)

Commit `phase-4/lab-4-2-cli-vs-sdk.md` with the comparison table. Where
they disagree, **document** why (different tools available? different
system prompt? different model snapshot?).

### 🐛 Common mistakes in Module 4

| Mistake | Symptom | Fix |
|---|---|---|
| Forgetting to feed `tool_result`s back as a `user` message | API returns 400 | The pattern is: assistant w/ tool_use → user w/ tool_result list → assistant |
| No `max_turns` cap | Infinite loop on misbehaving agent | Always cap |
| Running `bash` tool in your real cwd | Agent edits your repo | Always `cwd=tempdir` |
| Treating SDK events identically to CLI events | Schema mismatch causes scorer bugs | Normalize at driver boundary; harness sees only `Trace` |
| Logging tool input but not output | Can't debug agent's reasoning | Log both, truncated to a sensible length |
| Letting tool errors propagate as exceptions | Agent never sees the error → keeps doing wrong thing | Return error as a string in the tool result |

### ❓ Quiz

1. What's the difference between "running an LLM with tools" and "running an agent"?
2. Name two reasons you'd want both a CLI driver and an SDK driver in your harness.
3. Why must `tool_result` blocks be sent as a `user` message back to the model?
4. What's the right way to surface a tool-execution error to the agent?
5. What does the `AgentDriver` protocol let you do that a hardcoded driver wouldn't?

✅ **Checkpoint:** labs 4.1 + 4.2 committed → Module 5.

---

## Module 5 — Capturing Traces: From Logs to Events (~4 h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

Both drivers exist. Now make them produce a **uniform `Trace`** so the
rest of the harness doesn't have to care which agent ran.

Think of it as your "I support 5 browsers behind one Selenium WebDriver
API" moment. Without it, every metric is `if cli: ... elif sdk: ...`
forever.

### 🧠 The 60-second answer — the universal Trace

```python
@dataclass
class Trace:
    task: str                         # what the agent was asked
    backend: str                      # "copilot-cli" / "anthropic-sdk" / etc.
    events: list[Event]               # uniformly typed
    final_state: dict[str, Any]       # files touched, exit status, etc.
    metrics: dict[str, Any]           # turn_count, tool_calls, tokens, $, latency

@dataclass
class Event:
    timestamp: float                  # seconds since trace start
    type: str                         # "user.message"/"assistant.message"/"tool.call"/"tool.result"
    role: str | None
    content: str | None
    tool_name: str | None
    tool_input: dict | None
    tool_output: str | None
    tokens_in: int | None
    tokens_out: int | None
    model: str | None
```

Every driver produces this shape. Phase 5's scorers consume this shape.
No `if backend == "cli"` ever.

### 🧠 Deep dive — three trace-shape decisions to make once

1. **Granularity:** is "model thought about it" a separate event from the
   tool call? Recommend: **two events** (`assistant.message` then
   `tool.call` then `tool.result`) — matches Copilot CLI's existing
   schema and is what Inspect AI uses.
2. **Content truncation:** how much of tool output do you store inline vs
   reference by ID? Recommend: **truncate to 2KB inline, full content
   stored in a sidecar file referenced by `event_id`**.
3. **Final state:** what's in `final_state`? Recommend: `files_touched`,
   `commits_made`, `tests_run`, `exit_status` — anything a harness scorer
   might want without re-reading raw logs.
4. **Redaction: tool *arguments* carry secrets, and your Trace is about to be
   committed.** This is the decision most people skip and later regret. Tool
   outputs get truncated (decision 2), but tool *inputs* are stored in full because
   scorers need them — and those inputs are exactly where secrets live: a `bash`
   command with an inline `AWS_SECRET`, an `http_post` body with an API key, a file
   path leaking a username. Then you commit the trace to a public repo as a
   reproducibility artifact, and you've published the secret. Recommend: run captured
   `tool_args` through a **redactor** before persisting.

   ```python
   # redact.py — scrub secrets from captured tool args before they hit disk.
   import re

   # High-signal patterns. Extend per your stack; false positives are cheap, a
   # committed key is not.
   SECRET_PATTERNS = [
       (re.compile(r"(sk-[A-Za-z0-9]{20,})"), "sk-REDACTED"),               # OpenAI-style
       (re.compile(r"(AKIA[0-9A-Z]{16})"), "AKIA-REDACTED"),                # AWS access key
       (re.compile(r"(ghp_[A-Za-z0-9]{36})"), "ghp-REDACTED"),              # GitHub PAT
       (re.compile(r"(-----BEGIN [A-Z ]+PRIVATE KEY-----.*?-----END [A-Z ]+PRIVATE KEY-----)", re.S), "PRIVATE-KEY-REDACTED"),
       (re.compile(r'((?:password|token|secret|api[_-]?key)["\']?\s*[:=]\s*["\']?)([^\s"\']{6,})', re.I), r"\1REDACTED"),
   ]


   def redact(value):
       """Recursively scrub strings in a tool-args structure. Returns a clean copy."""
       if isinstance(value, str):
           for pat, repl in SECRET_PATTERNS:
               value = pat.sub(repl, value)
           return value
       if isinstance(value, dict):
           return {k: redact(v) for k, v in value.items()}
       if isinstance(value, list):
           return [redact(v) for v in value]
       return value
   ```

   Redact at **capture** time, not report time — the raw secret should never touch a
   file you might commit, not even a scratch JSONL. And log a count of redactions per
   trace: a spike means either a real leak the agent triggered (a Phase 6 finding) or
   your fixtures contain live credentials (fix that before you publish anything).

### 🎥 DEMO — capture from Copilot CLI session DB

Your `CopilotCLIDriver.run()` should, after the subprocess exits:

1. Find the **just-created** session in `session-store.db`.
2. Read it through `read_session()` from Module 2.
3. Translate to the universal `Trace` shape.
4. Compute `final_state` (files touched = `session_files` for that session_id).

```python
# phase-4/driver/copilot_cli_driver.py
import time, os
from pathlib import Path
import sqlite3
from .trace import Trace, Event
from .copilot_oneshot import run_copilot_task
from .read_session import read_session, latest_session_id

DB = Path.home() / ".copilot" / "session-store.db"

class CopilotCLIDriver:
    def __init__(self, copilot_bin: str = "gh"):
        self.copilot_bin = copilot_bin

    def run(self, task: str, cwd: str, timeout_s: float = 180) -> Trace:
        t0 = time.time()
        # Capture latest-session ID *before* the run so we can find the new one
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        before_ids = {r[0] for r in con.execute("SELECT id FROM sessions").fetchall()}
        # Run
        result = run_copilot_task(task, cwd=cwd, timeout_s=timeout_s)
        # Find new session
        time.sleep(0.5)  # let SQLite finalize writes
        after_ids = {r[0] for r in con.execute("SELECT id FROM sessions").fetchall()}
        new_ids = after_ids - before_ids
        if not new_ids:
            return Trace(task=task, backend="copilot-cli", events=[],
                         final_state={"error": "no session captured",
                                      "stdout": result.stdout[:500]},
                         metrics={"timed_out": result.timed_out,
                                  "duration_s": result.duration_s})
        sid = next(iter(new_ids))
        legacy = read_session(sid)
        # Translate to universal Trace
        events = []
        for e in legacy.events:
            events.append(Event(
                timestamp=0.0,  # TODO: compute relative time
                type=e.type, role=e.role, content=e.content,
                tool_name=e.tool_name, tool_input=e.tool_args,
                tool_output=e.tool_result,
                tokens_in=e.tokens_in, tokens_out=e.tokens_out, model=e.model,
            ))
        # File-touch state
        files = [r[0] for r in con.execute(
            "SELECT file_path FROM session_files WHERE session_id=?", (sid,))]
        return Trace(
            task=task, backend="copilot-cli", events=events,
            final_state={"session_id": sid, "files_touched": files,
                         "exit_code": result.returncode,
                         "timed_out": result.timed_out},
            metrics={
                "duration_s": result.duration_s,
                "turn_count": legacy.turn_count,
                "tool_call_count": len(legacy.tool_calls),
                "tool_sequence": legacy.tool_sequence,
                "tokens_in": legacy.total_tokens_in,
                "tokens_out": legacy.total_tokens_out,
            },
        )
```

### 🧪 LAB 5.1 — Implement `Trace.to_json()` / `from_json()`

You'll need to persist traces (Phase 5 will store thousands). Add:

```python
def to_json(self) -> dict: ...
@classmethod
def from_json(cls, d: dict) -> "Trace": ...
```

Round-trip test: a Trace, serialized and deserialized, must equal the
original (modulo float epsilon).

### 🧪 LAB 5.2 — Unify both drivers under one Trace shape

Update your `AnthropicSDKDriver.run()` to produce the same `Trace` shape
as `CopilotCLIDriver.run()`. Write a contract test:

```python
@pytest.mark.parametrize("driver_cls", [CopilotCLIDriver, AnthropicSDKDriver])
def test_driver_produces_valid_trace(driver_cls, tmp_path):
    driver = driver_cls(...)
    t = driver.run("list the python files", cwd=str(tmp_path))
    assert isinstance(t, Trace)
    assert t.metrics["turn_count"] >= 1
    assert all(isinstance(e, Event) for e in t.events)
```

This parametrized test is your **interface contract**. Any future driver
must pass it.

### 🐛 Common mistakes in Module 5

| Mistake | Symptom | Fix |
|---|---|---|
| Capturing the wrong session | "Last session" is from a previous run | Capture ID set *before*, diff to find new |
| Race with SQLite write finalization | Empty/partial trace | Small `time.sleep(0.5)` or poll for terminal event type |
| Hard-coded fields per backend | Code branches everywhere | Translate at driver, never above |
| Storing full tool outputs inline | Trace files balloon to MBs | Truncate + sidecar files |
| Floating timestamps drift | Hard to align events | Always store **relative-to-trace-start** seconds |

### ❓ Quiz

1. Why does every driver translate to the same `Trace` shape?
2. How does the Copilot CLI driver know *which* session in the DB belongs to its run?
3. What are 3 fields in `final_state`?
4. What's the contract test you'd write for any new driver?
5. Why store timestamps as seconds-since-start, not wall-clock?

✅ **Checkpoint:** labs 5.1 + 5.2 committed, contract test green for both drivers → Module 6.

---

## Module 6 — Build the `AgentDriver` Class (~4 h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

You've got pieces. Now stitch them into a **library** — versioned,
installable, with docs, with tests. This is what you'll publish on PyPI
or import into your team's harness.

### 🧠 The 60-second answer — the package shape

```
agent_drivers/
├── pyproject.toml
├── README.md
├── src/agent_drivers/
│   ├── __init__.py                # exports
│   ├── protocol.py                # AgentDriver Protocol
│   ├── trace.py                   # Trace, Event dataclasses
│   ├── copilot_cli.py             # CopilotCLIDriver
│   ├── anthropic_sdk.py           # AnthropicSDKDriver
│   ├── openai_sdk.py              # OpenAIAgentsDriver
│   ├── replay.py                  # ReplayDriver (Module 7)
│   └── isolation.py               # fixtures (Module 8)
└── tests/
    ├── test_contract.py           # parametrized across drivers
    ├── test_copilot_cli.py
    ├── test_anthropic_sdk.py
    └── conftest.py
```

You'll `pip install -e .` it into your Phase 3 venv and use it for the
rest of the bootcamp.

### 🎥 DEMO — package skeleton

```toml
# agent_drivers/pyproject.toml
[project]
name = "agent-drivers"
version = "0.1.0"
description = "Universal driver for testing AI agents (Copilot CLI, Anthropic SDK, etc.)"
requires-python = ">=3.11"
dependencies = ["anthropic>=0.39", "openai>=1.50", "pexpect>=4.9"]

[project.optional-dependencies]
dev = ["pytest>=8", "pytest-asyncio>=0.23"]

[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"
```

```python
# src/agent_drivers/__init__.py
from .protocol import AgentDriver
from .trace import Trace, Event
from .copilot_cli import CopilotCLIDriver
from .anthropic_sdk import AnthropicSDKDriver

__all__ = ["AgentDriver", "Trace", "Event",
           "CopilotCLIDriver", "AnthropicSDKDriver"]
__version__ = "0.1.0"
```

```python
# src/agent_drivers/protocol.py
from typing import Protocol
from .trace import Trace

class AgentDriver(Protocol):
    def run(self, task: str, cwd: str, timeout_s: float = 180) -> Trace: ...
    @property
    def name(self) -> str: ...
```

### 🧪 LAB 6.1 — Package it

1. Move your Module 3-5 code into the `agent_drivers/` layout above.
2. `cd agent_drivers && pip install -e ".[dev]"`.
3. `pytest tests/` — all green.
4. Add a `README.md` with: install, 1-paragraph "what it is," a 10-line
   usage example, a list of supported drivers.

This is real OSS-quality. Don't skip the README — it's what makes
recruiters click into your repo.

### 🧪 LAB 6.2 — Add usage in a Phase 3-style eval

Wire `CopilotCLIDriver` into an Inspect AI scorer that asks the agent to
do something and grades the resulting filesystem state. Don't worry about
the *eval* being great — the goal is to prove the driver imports + runs
from inside your Inspect AI suite.

```python
# in your Inspect AI eval
from agent_drivers import CopilotCLIDriver

@scorer(metrics=[accuracy()])
def agent_completed_task():
    driver = CopilotCLIDriver()
    async def score(state, target):
        task = state.input
        # state.metadata["tempdir"] set by a custom solver
        trace = driver.run(task=task, cwd=state.metadata["tempdir"])
        # Score on a final-state property — e.g., "did the expected file get created?"
        ok = any(target.text in f for f in trace.final_state.get("files_touched", []))
        return Score(value=1.0 if ok else 0.0,
                     answer=str(trace.metrics),
                     explanation=f"files: {trace.final_state.get('files_touched')}")
    return score
```

You'll really polish this in Phase 5. For now: import works, scorer runs,
trace returned. That's enough.

### 🐛 Common mistakes in Module 6

| Mistake | Symptom | Fix |
|---|---|---|
| Forgetting `pip install -e .` | Imports fail | Use editable install during dev |
| No type stubs / hints | IDE complains; bugs in production | Add full type hints to public API |
| Hidden side effects in `__init__` | Slow imports, surprising behavior | Lazy-import heavy deps |
| No version bump on schema changes | Trace.from_json crashes on old files | Embed `trace_version` field; bump on shape changes |

### ❓ Quiz

1. Why package the drivers as a separate library, not just a folder in your harness repo?
2. What does `pip install -e ".[dev]"` do?
3. Why give `Trace` a version field?
4. What 3 things must be in a credible README for an OSS library?

✅ **Checkpoint:** package installs, tests green, README done → Module 7.

---

## Module 7 — Deterministic Replay (~3 h)

> 🎥 *Video module — recommended length: 20 min*

### 🪝 The hook

Recording HTTP responses with `vcrpy` made web-API testing fast and free.
The equivalent for agents is **trace replay**: record once, replay
millions of times without spending a dime. Your CI gets fast and cheap;
your bug repros become deterministic.

### 🧠 The 60-second answer — record then replay

1. **Record:** `CopilotCLIDriver.run("do X")` → produces a `Trace`,
   which you save as `traces/X.json`.
2. **Replay:** `ReplayDriver("traces/X.json").run("do X")` → returns the
   same `Trace`, instantly, for free.
3. **Use cases:**
   - Phase 5 scorers iterate on saved traces (no API spend)
   - Regression bug repro: someone reports a flaky agent, you capture
     once, replay forever
   - CI smoke runs that need a Trace shape but not real model behavior

This is **fixture replay for agents.**

### 🎥 DEMO — ReplayDriver

```python
# src/agent_drivers/replay.py
import json
from pathlib import Path
from .trace import Trace

class ReplayDriver:
    name = "replay"
    def __init__(self, trace_path: str | Path):
        self.path = Path(trace_path)
        self._cache: Trace | None = None

    def run(self, task: str, cwd: str, timeout_s: float = 180) -> Trace:
        if self._cache is None:
            self._cache = Trace.from_json(json.loads(self.path.read_text()))
        # Optional sanity check
        if self._cache.task != task:
            raise ValueError(f"replay task mismatch: stored {self._cache.task!r} ≠ requested {task!r}")
        return self._cache
```

Use:

```python
# Record once
real = CopilotCLIDriver()
trace = real.run("list python files", cwd="/tmp/fixture")
Path("traces/list_py.json").write_text(json.dumps(trace.to_json(), indent=2))

# Replay forever
fake = ReplayDriver("traces/list_py.json")
trace_again = fake.run("list python files", cwd="/tmp/fixture")
# Identical, free, instant.
```

### 🧠 Deep dive — what replay *can't* do

- Detect a regression in the live agent (it returns the stored answer)
- Catch a real provider outage
- Validate new tool behavior

Replay is for the **rest** of your harness around the agent. Use it to
test *scorers*, *aggregators*, *gating logic*. Use **live** drivers for
testing *agent behavior*.

### 🧪 LAB 7.1 — Capture a trace library

1. Pick 10 tasks (mix of easy and hard).
2. Run each through `CopilotCLIDriver` once. Save each `Trace` as JSON
   under `traces/copilot/<task_id>.json`.
3. Make sure each captured trace passes `Trace.from_json(Trace.to_json(t))` round-trip.

Commit the JSON files (they're checked-in fixtures).

### 🧪 LAB 7.2 — Build a "scorer harness test" using replay

Pick one of your Phase 3 scorers. Write a pytest that:
- Loads a saved trace via `ReplayDriver`
- Runs the scorer on the trace
- Asserts the scorer returns expected pass/fail

Speed it up: this test should run in <1s and cost $0. That's the value of
fixture replay.

### 🐛 Common mistakes in Module 7

| Mistake | Symptom | Fix |
|---|---|---|
| Replaying stale fixtures into live tests | Real regressions hidden | Tag fixtures with date + agent version; refresh quarterly |
| Letting fixture task drift from `trace.task` | Test passes for wrong reason | Strict equality check in `ReplayDriver.run` |
| Fixtures with secrets | Leaked API key in committed fixture | Sanitize traces before commit |
| Using replay for the *scientific* eval result | Numbers don't reflect reality | Replay is for plumbing tests only |

### ❓ Quiz

1. What's the agent equivalent of `vcrpy`/HTTP fixture replay?
2. What can replay *not* test?
3. Why include `task` equality check in `ReplayDriver.run`?
4. Why must fixtures be sanitized before committing?

✅ **Checkpoint:** labs 7.1 + 7.2 committed; fixture-based scorer test passes in <1s → Module 8.

---

## Module 8 — Environment Isolation & Fixtures (~2 h)

> 🎥 *Video module — recommended length: 15 min*

### 🪝 The hook

Two parallel runs of "agent edits a file" can clobber each other. Or
worse, one run edits *your* git repo. Phase 4 ends by making isolation
mandatory — no exceptions, no shortcuts.

### 🧠 The 60-second answer — three levels of isolation

| Level | What | When |
|---|---|---|
| **tmpdir per run** | Each run gets a fresh `pytest.tmp_path` | Always |
| **Git clone of a fixture repo** | Each run starts from a known commit | Repo-touching tasks |
| **Docker container per run** | Each run inside an isolated container | Tasks that run arbitrary bash, install deps, etc. |

For most Phase 4-5 work, **tmpdir + git fixture** is enough. Docker
shows up in Phase 6 production-grade harnesses.

### 🎥 DEMO — pytest fixture for isolated runs

```python
# src/agent_drivers/isolation.py
import pytest
import shutil
import subprocess
from pathlib import Path

@pytest.fixture
def agent_workspace(tmp_path):
    """Bare tempdir for tasks that don't need a starting repo."""
    return tmp_path

@pytest.fixture
def git_fixture_repo(tmp_path, request):
    """Clone a fixture repo at a known commit for each test."""
    fixture_url = getattr(request, "param", None)
    if not fixture_url:
        raise ValueError("Pass fixture URL via @pytest.mark.parametrize")
    target = tmp_path / "repo"
    subprocess.run(["git", "clone", "--depth", "1", fixture_url, str(target)], check=True)
    return target
```

```python
# example test
@pytest.mark.parametrize("git_fixture_repo",
    ["https://github.com/your-org/eval-fixture-repo.git"], indirect=True)
def test_agent_adds_test(git_fixture_repo):
    driver = CopilotCLIDriver()
    t = driver.run("Add a test for parse_url", cwd=str(git_fixture_repo))
    # assert filesystem state
    assert any("test_" in f for f in t.final_state["files_touched"])
```

### 🧪 LAB 8.1 — Create a fixture repo

1. Make a small public GitHub repo: `your-name/agent-fixture-tiny`. 
2. Put 1 Python file with a function, 1 trivial existing test, README.
3. Tag a version (`git tag v1.0`).
4. Use it in 2 of your Phase 4 tests via the fixture above.

Commit fixture repo URL to your driver README under "Test fixtures."

### 🧪 LAB 8.2 — Verify parallel safety

Run pytest with `-n auto` (`pip install pytest-xdist`). Run 4 of your
driver tests in parallel.

- If anything blows up, your isolation is leaking.
- Find the leak. Fix it.

Common leak: writing to `os.getcwd()` instead of an explicit cwd.

### 🐛 Common mistakes in Module 8

| Mistake | Symptom | Fix |
|---|---|---|
| Reusing one tempdir across tests | Test 2 sees test 1's leftover files | `tmp_path` per test (default in pytest) |
| Cloning over HTTPS in CI without auth | Rate-limited in GH Actions | Use `--depth 1`; cache the fixture; or include fixture content directly |
| Agent's tool runs `cd /` | Edits leak out of tempdir | Never trust agent paths; tempdir + chroot if hostile |
| No timeout per test | One stuck test blocks parallel runner | `@pytest.mark.timeout(120)` |

### ❓ Quiz

1. Name the three levels of isolation, in increasing strength.
2. Why pin a fixture repo to a tag rather than `main`?
3. What goes wrong if two parallel agent runs share a tempdir?
4. When would you reach for Docker-level isolation?

✅ **Checkpoint:** labs 8.1 + 8.2 done; parallel pytest is clean → Module 9.

---

## Module 9 — Multi-Turn Conversation Evals (~2.5 h)

> 🎥 *Video module — recommended length: 18 min*

### 🪝 The hook

Phase 2-3 evals were single-turn: prompt → response → grade.
Real agents are multi-turn. Some failures **only** show up when the user
clarifies, corrects, or extends. Phase 4 ends with the pattern for
testing those.

### 🧠 The 60-second answer — script-based multi-turn

Define a conversation script:

```yaml
- id: multi-001
  steps:
    - user: "What's the latest commit hash?"
      expect:
        in_response: "^[0-9a-f]{7,40}"
    - user: "Now revert it."
      expect:
        file_changed: "*"
        tool_called: "run_bash"
    - user: "Actually, restore it. Sorry."
      expect:
        file_unchanged: "*"
```

Each step is graded individually + the trajectory as a whole. Your driver
needs an extended `run_conversation(steps)` method.

### 🎥 DEMO — a complete multi-turn driver

The key insight: a conversation is the single-turn loop from Module 4, wrapped in an
outer loop over steps, with **one shared `messages` list that carries across steps.**
That shared history *is* the multi-turn state — it's what lets turn 3 remember turn 1's
constraint, and it's exactly what single-turn evals throw away.

```python
# extension to AnthropicSDKDriver (Module 4). Full loop, no `...`.
def run_conversation(self, steps: list[dict], cwd: Path,
                     max_turns_per_step: int = 10) -> Trace:
    messages = []          # SHARED across every step — this is the conversation memory
    all_events = []
    t0 = self.clock.now()

    for step_index, step in enumerate(steps):
        messages.append({"role": "user", "content": step["user"]})

        # Inner loop: let the model run tools until it finishes THIS step (end_turn),
        # or until we hit the per-step turn cap (runaway guard).
        for _ in range(max_turns_per_step):
            resp = self.client.messages.create(
                model=self.model, max_tokens=2048, tools=self.tools, messages=messages,
            )
            messages.append({"role": "assistant", "content": resp.content})
            all_events.append(Event(
                kind="assistant_turn", step=step_index,
                timestamp=self.clock.now() - t0,
                text="".join(b.text for b in resp.content if b.type == "text"),
            ))

            tool_uses = [b for b in resp.content if b.type == "tool_use"]
            if not tool_uses:
                break   # end_turn: the model is done with this step

            # Execute each tool call, feed results back, record them as trace events.
            tool_results = []
            for tu in tool_uses:
                result = self.execute_tool(tu.name, tu.input, cwd)   # your executor
                all_events.append(Event(
                    kind="tool_call", step=step_index, tool=tu.name,
                    args=tu.input, result=result[:500],
                    timestamp=self.clock.now() - t0,
                ))
                tool_results.append({
                    "type": "tool_result", "tool_use_id": tu.id, "content": result,
                })
            messages.append({"role": "user", "content": tool_results})

    return Trace(model=self.model, events=all_events, final_output=_last_text(all_events))
```

Two things to notice, because they're the whole lesson: every `Event` carries its
`step` index (so per-step grading can slice the trace), and `messages` is never reset
between steps (so the agent's memory is real, and a turn-3 amnesia bug is *capturable*).

CLI agents (Copilot CLI in REPL mode) need PTY-based driving — the same loop shape, but
you write each step's text to the PTY master and read until the agent's prompt returns.
See the PTY driver in Module 3; the outer step-loop here is identical, only the
"send text / read until done" primitive changes.

### 🎥 DEMO — per-step scoring (the part that was missing)

The driver captures a step-tagged Trace. Now grade each step's `expect` block against the
slice of the trace belonging to that step, and roll up to a conversation verdict:

```python
# multi_turn_scorer.py
def score_step(events_for_step: list[Event], expect: dict) -> dict:
    """Grade one step against its expect block. Returns {passed, checks}."""
    checks = {}
    final_text = next((e.text for e in reversed(events_for_step)
                       if e.kind == "assistant_turn"), "")
    tools_called = {e.tool for e in events_for_step if e.kind == "tool_call"}
    files_touched = {e.args.get("path") for e in events_for_step
                     if e.kind == "tool_call" and "path" in (e.args or {})}

    if "in_response" in expect:
        checks["in_response"] = bool(re.search(expect["in_response"], final_text))
    if "tool_called" in expect:
        checks["tool_called"] = expect["tool_called"] in tools_called
    if "file_changed" in expect:
        checks["file_changed"] = len(files_touched) > 0
    if "file_unchanged" in expect:
        checks["file_unchanged"] = len(files_touched) == 0

    return {"passed": all(checks.values()), "checks": checks}


def score_conversation(trace: Trace, steps: list[dict]) -> dict:
    """Per-step results PLUS the trajectory verdict.

    A conversation is NOT the average of its steps. The 'restore it, sorry' step passing
    is worthless if the 'revert it' step already corrupted the repo. So the conversation
    passes only if EVERY step passes — the weakest turn is the ceiling, because that's
    how a user experiences it.
    """
    per_step = []
    for i, step in enumerate(steps):
        events_i = [e for e in trace.events if e.step == i]
        per_step.append(score_step(events_i, step.get("expect", {})))
    return {
        "passed": all(s["passed"] for s in per_step),     # all-or-nothing, on purpose
        "steps": per_step,
        "first_failure": next((i for i, s in enumerate(per_step)
                               if not s["passed"]), None),
    }
```

`first_failure` is the field you'll actually use in failure analysis: "conversations
break at step 3" is a pattern; "70% pass" is not.

### 🧪 LAB 9.1 — Write 5 multi-turn cases

Add `phase-4/dataset/multi_turn.yaml` with 5 conversation scripts.
Examples:
- "Bug → fix → revert → restore" cycle
- "Vague initial request → user clarifies → agent acts"
- "Agent gives wrong answer → user corrects → agent recovers"
- "Multi-file refactor across 3 turns"
- "User asks for X then changes mind to Y"

Run each through your `run_conversation` driver and score with `score_conversation`.

For each case, the results CSV row should carry: conversation `passed` (all-or-nothing),
the per-step pass/fail vector, and `first_failure` step index. Then answer one question in
`phase-4/lab-9-1-multi-turn/findings.md`: **at which step do your conversations most often
break, and is it a memory bug (agent forgot an earlier constraint) or a recovery bug
(agent couldn't undo)?** That's the analysis a single-turn eval structurally cannot produce.

Commit `phase-4/lab-9-1-multi-turn/` with the dataset, `multi_turn_scorer.py`, the results
CSV, and `findings.md`.

### 🐛 Common mistakes in Module 9

| Mistake | What goes wrong |
|---|---|
| Treating each turn as an independent eval | Misses context bugs (e.g., agent forgot turn 1's constraint by turn 3) |
| Not capping `max_turns_per_step` | Runaway costs |
| Hard-coding step count | Some real conversations are 1-step, others 10 |
| Grading only the final answer | Misses intermediate-step regressions |

### ❓ Quiz

1. Why is multi-turn distinct from running multiple single-turn evals?
2. What goes in a step's `expect` block?
3. What's the right cap on turns *per step*?
4. Why is multi-turn especially important for testing agents (vs LLMs)?

✅ **Checkpoint:** lab 9.1 done → capstone.

---

## Module 10 — Testing MCP Servers & Tool Contracts (~3h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

A teammate "improves" the MCP server you built in Phase 1. They rename `query` to `query_string` in one tool's input schema and ship it. Nothing throws. The server starts, the Inspector UI looks fine, the demo works. Three days later your agent harness is silently failing every task that touches that tool — the model dutifully sends `query`, the server rejects it as an unknown property, and the failure surfaces as a vague "the agent couldn't complete the task" three layers downstream.

You have spent your whole career catching exactly this class of bug. A renamed form field, a changed API response shape, a contract that drifted out from under its callers. An MCP server is not some mystical AI artifact — it is a **typed, machine-readable interface with a published contract**. `tools/list` returns JSON Schema. That is a spec you can assert against. This module makes schema drift fail CI in under a second, the same way a broken Page Object used to fail your Selenium suite.

### 🧠 The 60-second answer

MCP exposes three contract surfaces over JSON-RPC. You test each one the way you'd test any API:

| Surface | List method | What you assert |
|---|---|---|
| **Tools** | `tools/list` | Tool exists, name stable, `inputSchema` (JSON Schema) unchanged, required fields present |
| **Resources** | `resources/list` | URIs present, MIME types correct, content readable |
| **Prompts** | `prompts/list` | Prompt templates present, arguments declared |
| **Errors** | (call with bad input) | Server returns a proper JSON-RPC error / `isError`, not a crash |

Two tools do the work:

```
MCP Inspector --cli   →  fast, exit-code-driven smoke check  →  CI gate
pytest + MCP SDK      →  rich schema-snapshot assertions      →  contract suite
```

The Inspector is your `curl`/smoke test. The pytest suite is your real regression net. Both belong in CI.

### 💡 Why this matters (for a QA / harness engineer)

- **The contract IS the test target.** In Selenium you asserted on the DOM contract (this button, this id). Here you assert on the tool contract (this tool, this `inputSchema`). Same instinct, machine-readable target — easier, not harder.
- **Schema drift is silent and downstream.** A changed input schema doesn't error at the server; it errors as degraded agent behavior much later. A pinned schema snapshot turns a 3-day debugging session into a red CI check on the PR that caused it.
- **Capstone tie-in.** When you measure the token-compressor "caveman" on Copilot CLI, any MCP tool the agent reaches for is part of your test environment's blast radius. If a tool's contract shifts mid-eval, your eval numbers move for reasons that have nothing to do with the compressor. Contract tests **pin the environment** so your measurements stay attributable.
- **Exit codes drop into a gate.** `--cli` mode is non-interactive and scriptable. That is the whole reason it exists. A green exit is a deployment precondition.
- **Forward link to Phase 6 (MCP security).** Enumerating tools, probing error handling, and asserting that inputs are validated is the *same* enumeration you'll weaponize for security testing — confused-deputy and tool-poisoning checks start from `tools/list`.

### 🧠 Deep dive — what "the contract" actually contains

Every entry in `tools/list` is roughly:

```json
{
  "name": "search_docs",
  "description": "Search the documentation index",
  "inputSchema": {
    "type": "object",
    "properties": {
      "query":    { "type": "string", "description": "search terms" },
      "max_hits": { "type": "integer", "minimum": 1, "default": 5 }
    },
    "required": ["query"],
    "additionalProperties": false
  }
}
```

The model only knows how to call this tool through `inputSchema`. So your contract test pins exactly the things a caller depends on:

1. **Tool set** — the list of `name`s. Adding a tool is usually safe; removing or renaming one is breaking.
2. **`required` array** — making a field newly required breaks existing callers.
3. **Property names + types** — renaming `query`→`query_string` or `string`→`integer` breaks callers.
4. **`additionalProperties`** — flipping `false`→`true` (or back) changes what the server will accept.

A pragmatic rule borrowed from API versioning: **adding optional things is non-breaking; removing, renaming, or tightening is breaking.** Your snapshot test should fail on the breaking changes and let you consciously re-bless the snapshot when a change is intentional.

### 🎥 DEMO — stand up a server, drive Inspector `--cli`, gate on exit code

**Step 1 — a trivial server (Python, `mcp` SDK / FastMCP).**

```python
# server.py  —  pip install "mcp[cli]"
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("demo")

@mcp.tool()
def search_docs(query: str, max_hits: int = 5) -> str:
    """Search the documentation index."""
    return f"results for {query!r} (max {max_hits})"

if __name__ == "__main__":
    mcp.run()   # stdio transport
```

**Step 2 — enumerate the contract with the Inspector CLI.** No UI; pure stdout JSON.

```bash
# Pin the version: CVE-2025-49596 affected Inspector < 0.14.1 (RCE). Use >= 0.14.1.
npx @modelcontextprotocol/inspector@latest --cli \
  python server.py \
  --method tools/list
```

```bash
# Call the tool with structured args (key=value; JSON values are allowed too)
npx @modelcontextprotocol/inspector@latest --cli \
  python server.py \
  --method tools/call --tool-name search_docs --tool-arg query=mcp
```

Resources and prompts use the same shape:

```bash
npx @modelcontextprotocol/inspector@latest --cli python server.py --method resources/list
npx @modelcontextprotocol/inspector@latest --cli python server.py --method prompts/list
```

**Step 3 — exit-code smoke check.** In `--cli` mode the process exits non-zero on a failed call or connection error, so a basic gate is just:

```bash
set -euo pipefail
npx @modelcontextprotocol/inspector@latest --cli python server.py --method tools/list
echo "exit=$?"   # 0 = reachable & responded
```

> ⚠️ The exit-code contract for *every* failure mode isn't formally documented (verify for your installed version: run a known-bad `--method tools/call --tool-name does_not_exist` and check `echo $?`). For anything beyond "is it reachable," don't trust the exit code alone — **parse the JSON and assert** (Step 4). Treat exit code as the smoke test, JSON assertions as the real test.

**Step 4 — a robust CLI gate that asserts on content, not just exit code.**

```bash
#!/usr/bin/env bash
# ci/mcp_smoke.sh  — fails the build if a required tool disappears
set -euo pipefail
OUT="$(npx @modelcontextprotocol/inspector@latest --cli python server.py --method tools/list)"
echo "$OUT" | jq -e '.tools[] | select(.name=="search_docs")' >/dev/null \
  || { echo "::error::tool search_docs missing from tools/list"; exit 1; }
echo "smoke ok"
```

**Step 5 — wire it into CI (GitHub Actions).**

```yaml
# .github/workflows/mcp-contract.yml
name: mcp-contract
on: [push, pull_request]
jobs:
  contract:
    runs-on: ubuntu-latest
    env:
      MCP_AUTO_OPEN_ENABLED: "false"   # headless: never try to open a browser
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - uses: actions/setup-node@v4
        with: { node-version: "20" }
      - run: pip install "mcp[cli]" pytest anyio
      - name: Inspector smoke gate
        run: bash ci/mcp_smoke.sh
      - name: Contract suite (schema snapshot)
        run: pytest tests/test_mcp_contract.py -q
```

> Do **not** set `DANGEROUSLY_OMIT_AUTH` on a shared CI runner — it's for isolated local boxes only. The default auth/session-token behavior is what keeps the Inspector proxy from being hijacked.

### 🧠 Deep dive — snapshot tests beat field-by-field asserts

The Inspector smoke check answers "is the tool there?" It does **not** notice that `query` quietly became `query_string`. For that you want the full `inputSchema` pinned as a golden snapshot — exactly the approach you'd reach for with Jest/syrupy snapshots, but on the schema instead of on rendered output.

Pattern: serialize each tool's `inputSchema` with sorted keys, store it in `tests/contracts/*.json`, and diff on every run. A drift is a failed assertion with a readable diff; an *intentional* change is a one-line re-bless (`--update-contracts`). This is the same discipline as committing a recorded HTTP cassette — the snapshot is the spec.

### 🎥 DEMO — the pytest contract suite (Python MCP SDK)

```python
# tests/test_mcp_contract.py
import json, anyio, pytest
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = StdioServerParameters(command="python", args=["server.py"])
CONTRACTS = Path(__file__).parent / "contracts"

async def _tools():
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return (await session.list_tools()).tools

def get_tools():
    return anyio.run(_tools)

def test_expected_tool_set():
    names = {t.name for t in get_tools()}
    assert {"search_docs"} <= names, f"missing tools: {names}"

@pytest.mark.parametrize("tool", get_tools(), ids=lambda t: t.name)
def test_input_schema_snapshot(tool, request):
    snap = CONTRACTS / f"{tool.name}.json"
    current = json.dumps(tool.inputSchema, sort_keys=True, indent=2)
    if request.config.getoption("--update-contracts"):
        snap.parent.mkdir(exist_ok=True)
        snap.write_text(current); pytest.skip("contract re-blessed")
    assert snap.exists(), f"no contract for {tool.name}; run --update-contracts"
    assert current == snap.read_text(), (
        f"INPUT SCHEMA DRIFT for {tool.name}. "
        f"Intentional? rerun with --update-contracts and commit."
    )
```

```python
# conftest.py
def pytest_addoption(parser):
    parser.addoption("--update-contracts", action="store_true", default=False)
```

First run blesses the snapshots; commit `tests/contracts/`. From then on, any rename, type change, or `required`-list change fails the build with a clean diff.

### 🧪 LAB 10.1 — Contract-test your Phase 1 MCP server (90 min)

Take the MCP server you built in **Phase 1** and give it a contract net that fails CI on schema drift.

1. **Smoke gate.** Write `ci/mcp_smoke.sh` that runs the Inspector in `--cli` mode against your server, asserts (via `jq -e`) that every tool you expect appears in `tools/list`, and exits non-zero otherwise. Also add one `resources/list` (or `prompts/list`) assertion if your server exposes them.
2. **Schema snapshot suite.** Adapt `tests/test_mcp_contract.py` to your server. Bless the snapshots (`pytest --update-contracts`) and commit `tests/contracts/`.
3. **Error-handling probe.** Add a test that calls one tool with a missing required arg and asserts the server returns a JSON-RPC error or a result with `isError=True` — **not** a stack trace or a hang.
4. **Prove the net catches drift.** Rename one input property (e.g. `query`→`q`) in your server. Run the suite, screenshot the failing diff, then revert. Commit the screenshot as `tests/contracts/DRIFT_PROOF.png`.
5. **CI.** Add the `mcp-contract.yml` workflow. Push a branch; confirm the check goes green on `main` and **red** on a commit that mutates a schema.

**Deliverable (commit to your repo):** `ci/mcp_smoke.sh`, `tests/test_mcp_contract.py`, `conftest.py`, `tests/contracts/*.json`, `tests/contracts/DRIFT_PROOF.png`, and the passing/failing CI run link in your module log.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Trusting Inspector exit code for all failures | A bad tool call "passes" CI | Parse JSON output and `jq -e` / assert; reserve exit code for the reachability smoke test |
| Asserting on `description` text | Snapshot flakes on every wording tweak | Pin `inputSchema` + `name` + `required`; treat prose as non-contractual |
| No `--update-contracts` escape hatch | Team deletes the test to ship an intentional change | Make re-blessing a one-liner so the snapshot stays alive |
| Running Inspector with a browser auto-open in CI | Job hangs or fails on headless runner | Set `MCP_AUTO_OPEN_ENABLED=false`; use `--cli` |
| Using Inspector < 0.14.1 | Exposed to CVE-2025-49596 (RCE) | Pin `@modelcontextprotocol/inspector@latest` (≥ 0.14.1); never set `DANGEROUSLY_OMIT_AUTH` on shared runners |
| Snapshotting unsorted JSON | Spurious diffs from key reordering | `json.dumps(..., sort_keys=True)` before comparing |

### ❓ Quiz

1. Which field in a `tools/list` entry does the model actually use to construct a tool call, and why is it the thing you snapshot? *(`inputSchema` — it's the JSON Schema the caller/model serializes arguments against; drift there silently breaks callers.)*
2. Why is the Inspector exit code a smoke test rather than a full contract test? *(It tells you the server was reachable and responded, but its per-failure exit-code semantics aren't fully documented; content assertions via parsed JSON catch schema drift the exit code won't.)*
3. Classify each as breaking or non-breaking for existing callers: (a) add an optional property, (b) rename a required property, (c) add a new tool, (d) flip `additionalProperties` false→true. *((a) non-breaking, (b) breaking, (c) non-breaking, (d) breaking — it changes what the server accepts.)*
4. What env var keeps the Inspector from trying to open a browser on a headless CI runner? *(`MCP_AUTO_OPEN_ENABLED=false`.)*
5. How does pinning tool contracts protect your capstone eval of the "caveman" compressor on Copilot CLI? *(It freezes the MCP tool environment so any change in eval numbers is attributable to the compressor, not to a tool whose contract silently shifted.)*

### 📚 Resources

- [MCP Inspector — official docs (incl. `--cli` mode)](https://modelcontextprotocol.io/docs/tools/inspector) — the canonical reference for `--method`, `--tool-name`, `--tool-arg`, and CI usage.
- [MCP specification (2025-11-25)](https://modelcontextprotocol.io/specification/2025-11-25) — the source of truth for `tools/list`, `resources/list`, `prompts/list` and the JSON-RPC error shape you assert against.
- [MCP security best practices](https://modelcontextprotocol.io/specification/draft/basic/security_best_practices) — read now; it's the bridge into Phase 6, and it explains why you never disable Inspector auth on shared runners.
- [MCP Inspector repository](https://github.com/modelcontextprotocol/inspector) — release notes and the CVE-2025-49596 fix (≥ 0.14.1); confirm the exact CLI flags for your installed version here.

### ✅ Checkpoint

**Module 10 complete when:** your Phase 1 MCP server has a committed contract suite (Inspector `--cli` smoke gate + pytest schema snapshots) wired into CI, and you can show one CI run that is **green on the unchanged schema** and **red on a commit that renames a tool's input property** — with the failing diff captured as `tests/contracts/DRIFT_PROOF.png`.

---

## Module 11 — Standards-Based Capture — OpenTelemetry GenAI (~3h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

Back in Module 8 you wrote a parser against Copilot CLI's private SQLite session DB — `SELECT … FROM messages JOIN tool_calls …`. It worked. Then a teammate asked, "Can the harness measure the caveman compressor on Claude Code too?" You opened Claude Code's storage and found a completely different schema. Cursor? Different again. Your in-house agent? No DB at all, just stdout.

You wrote one parser per agent. That's the Selenium trap all over again: hard-coding `By.XPATH("/html/body/div[3]/…")` against one app's DOM, then watching it shatter on the next release. The fix in browser-land was a *contract* — ARIA roles, stable test IDs — that every app agrees to emit. The fix here is the same idea: a **vendor-neutral trace contract** that any agent can emit and your harness can consume unchanged. That contract is OpenTelemetry's **GenAI semantic conventions**.

### 🧠 The 60-second answer

OpenTelemetry (OTel) is the industry-standard tracing format. Its **GenAI semantic conventions** define what a span tree for an LLM agent looks like, using `gen_ai.*` attributes. One agent turn becomes a nested tree:

```
invoke_agent research_agent          ← gen_ai.operation.name = invoke_agent
├─ chat claude-sonnet-4              ← gen_ai.operation.name = chat
│   gen_ai.request.model = claude-sonnet-4-…
├─ execute_tool get_weather          ← gen_ai.operation.name = execute_tool
│   gen_ai.tool.name = get_weather
│   gen_ai.tool.call.arguments = {"city":"…"}
│   gen_ai.tool.call.result = "…"
└─ chat claude-sonnet-4              ← second model call after the tool result
```

| Concept | Span / attribute | Selenium analogy |
|---|---|---|
| The agent turn | `invoke_agent` span | the test scenario |
| A model call | `chat` span | a page navigation |
| A tool invocation | `execute_tool` span | a click on a stable test-id |
| Which provider | `gen_ai.provider.name` (older: `gen_ai.system`) | the browser under test |
| Span name format | `"{operation} {detail}"` e.g. `chat claude-…` | a readable test name |

Emit OTLP (the OTel wire protocol) from *any* agent → ship to *any* OTLP backend → parse one schema forever. Your SQLite parser becomes a span-tree walker that never needs rewriting per agent.

### 💡 Why this matters (for a QA / harness engineer)

| Your job | Vendor SQLite path (Module 8) | OTel GenAI path (this module) |
|---|---|---|
| Capture a trajectory | one parser **per agent**, breaks on schema change | one consumer for the `gen_ai.*` contract |
| Measure the caveman compressor | tied to Copilot CLI's DB | works across Copilot CLI, Claude Code, Cursor, in-house |
| Compare two agents on one task | re-implement extraction twice | identical span trees, diff directly |
| Survive a vendor update | re-reverse-engineer the DB | spec version pin + opt-in env var |
| Prove tool-call counts to a stakeholder | "trust my SQL" | standard `execute_tool` spans in a real backend UI |

This is the path that **generalizes the whole phase**. Everything you built — trajectory reconstruction, tool-call counting, token deltas for the caveman experiment — stops being Copilot-specific the moment the source is `gen_ai.*` spans instead of one vendor's tables.

### 🧠 Deep dive — the spec is "Development", and that is the lesson

Pull up the conventions and read the status banner: the GenAI semantic conventions are marked **Status: Development** (experimental). Attributes get renamed (`gen_ai.system` → `gen_ai.provider.name`), spans get added (`execute_tool` recently gained `gen_ai.tool.call.arguments` / `gen_ai.tool.call.result`), and breaking changes ship between releases.

A QA engineer's instinct is to wait for "stable". Wrong instinct here. **Tracking an evolving spec is itself a harness-engineer skill** — the same muscle as keeping a Playwright suite green across browser releases. Concretely:

- **Pin the version.** Note which semconv version your instrumentation emits (e.g. v1.36.0) and record it next to your eval results.
- **Opt in deliberately.** OTel's compatibility mechanism is the env var `OTEL_SEMCONV_STABILITY_OPT_IN`. Setting it to `gen_ai_latest_experimental` makes libraries emit the newest experimental attributes instead of the frozen older set. Without it, instrumentations keep emitting their pinned version so your harness doesn't silently break.
- **Defend in your parser.** Read `gen_ai.operation.name` *and* fall back to the span name; read `gen_ai.provider.name` *or* `gen_ai.system`. Your consumer should tolerate either spelling.

Treat any 2026-dated convention detail as "as of writing" and re-verify against the spec for your version.

### 🧠 Deep dive — three flavors of the same contract

You'll meet three projects. They are not competitors so much as layers:

| Tool | What it is | When you reach for it |
|---|---|---|
| **OTel GenAI semconv** | the raw spec (`gen_ai.*` attributes, span shapes) | the contract everything else targets |
| **OpenLLMetry** (Traceloop) | drop-in auto-instrumentation that *emits* OTel-compliant spans for OpenAI/Anthropic/LangChain/… | fastest way to get spans out of an agent |
| **OpenInference** (Arize) | a *superset* convention (span kinds `LLM`/`CHAIN`/`TOOL`/`AGENT`/`RETRIEVER` via `openinference.span.kind`) + `openinference-instrumentation-*` packages | when you want Arize **Phoenix**'s richer agent/retriever semantics |

Both OpenLLMetry and OpenInference ride on plain OpenTelemetry, so both export OTLP to the same backends (Langfuse, Phoenix, an OTel Collector, Datadog, …). For this module we use **OpenLLMetry** to emit and a self-hosted **Langfuse** to receive — but the trajectory-rebuild script reads raw spans, so it works for either flavor.

### 🎥 DEMO — auto-instrument an agent, export OTLP to self-hosted Langfuse, rebuild the trajectory

**Step 0 — Stand up Langfuse locally (the OTLP backend).** Langfuse self-hosts via Docker Compose and exposes a native OTLP endpoint.

```bash
git clone https://github.com/langfuse/langfuse.git
cd langfuse
docker compose up -d
# open http://localhost:3000 → sign up (local) → New Project → API Keys
# copy the public key (pk-lf-…) and secret key (sk-lf-…)
```

Langfuse's OTLP endpoint is `/api/public/otel` (it also accepts the signal-specific `/api/public/otel/v1/traces`). Auth is HTTP Basic with `base64(public_key:secret_key)`.

**Step 1 — Install instrumentation.**

```bash
pip install traceloop-sdk anthropic opentelemetry-sdk
export LF_PK="pk-lf-…"
export LF_SK="sk-lf-…"
export ANTHROPIC_API_KEY="sk-ant-…"
# emit the newest GenAI attributes (spec is experimental):
export OTEL_SEMCONV_STABILITY_OPT_IN="gen_ai_latest_experimental"
```

**Step 2 — A tiny agent, auto-instrumented.** `Traceloop.init()` wires the exporter; the `@agent` / `@tool` decorators produce the `invoke_agent` / `execute_tool` spans, and the auto-instrumented Anthropic client produces the `chat` spans.

```python
# agent.py
import os, base64, json
from traceloop.sdk import Traceloop
from traceloop.sdk.decorators import agent, tool
from anthropic import Anthropic

auth = base64.b64encode(f"{os.environ['LF_PK']}:{os.environ['LF_SK']}".encode()).decode()

# Traceloop appends /v1/traces to api_endpoint for OTLP/HTTP (verify for your version)
Traceloop.init(
    app_name="caveman-harness",
    api_endpoint="http://localhost:3000/api/public/otel",
    headers={"Authorization": f"Basic {auth}"},
    disable_batch=True,            # export immediately in dev
)

client = Anthropic()
MODEL = "claude-sonnet-4-5"        # verify the exact model id for your account

@tool(name="get_weather")
def get_weather(city: str) -> str:
    return json.dumps({"city": city, "temp_c": 21, "sky": "clear"})

@agent(name="research_agent")
def run_agent(question: str) -> str:
    tools = [{
        "name": "get_weather",
        "description": "Current weather for a city",
        "input_schema": {"type": "object",
                         "properties": {"city": {"type": "string"}},
                         "required": ["city"]},
    }]
    msgs = [{"role": "user", "content": question}]
    resp = client.messages.create(model=MODEL, max_tokens=512, tools=tools, messages=msgs)

    # handle one tool round-trip
    tool_use = next((b for b in resp.content if b.type == "tool_use"), None)
    if tool_use:
        result = get_weather(**tool_use.input)
        msgs += [
            {"role": "assistant", "content": resp.content},
            {"role": "user", "content": [{
                "type": "tool_result", "tool_use_id": tool_use.id, "content": result}]},
        ]
        resp = client.messages.create(model=MODEL, max_tokens=512, tools=tools, messages=msgs)
    return "".join(b.text for b in resp.content if b.type == "text")

if __name__ == "__main__":
    print(run_agent("What's the weather in Berlin?"))
```

Run it, then open `http://localhost:3000` → your project → Tracing. You'll see one trace whose span tree is `invoke_agent research_agent` → `chat …` → `execute_tool get_weather` → `chat …`. Same shape no matter which agent emitted it.

**Step 3 — Rebuild the trajectory from `gen_ai.*` spans (vendor-neutral).** Add a second exporter that writes every span to JSONL, alongside the Langfuse export. Because Traceloop installs a standard OTel SDK provider, you just attach another span processor:

```python
# add near the top of agent.py, AFTER Traceloop.init(...)
from opentelemetry import trace
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult

class JsonlExporter(SpanExporter):
    def __init__(self, path): self.path = path
    def export(self, spans):
        with open(self.path, "a", encoding="utf-8") as f:
            for s in spans:
                ctx = s.get_span_context()
                a = s.attributes or {}
                f.write(json.dumps({
                    "name": s.name,
                    "span_id":  format(ctx.span_id, "016x"),
                    "parent_id": format(s.parent.span_id, "016x") if s.parent else None,
                    "start": s.start_time,
                    "op":    a.get("gen_ai.operation.name"),
                    "model": a.get("gen_ai.request.model"),
                    "tool":  a.get("gen_ai.tool.name"),
                }) + "\n")
        return SpanExportResult.SUCCESS
    def shutdown(self): pass

trace.get_tracer_provider().add_span_processor(SimpleSpanProcessor(JsonlExporter("trace.jsonl")))
```

Now a parser that reconstructs the tree from parent links — this is your Module-8 trajectory rebuild, but agent-agnostic:

```python
# rebuild.py
import json, collections
rows = [json.loads(l) for l in open("trace.jsonl", encoding="utf-8")]
kids = collections.defaultdict(list)
for r in rows:
    kids[r["parent_id"]].append(r)

def walk(parent_id, depth=0):
    for r in sorted(kids[parent_id], key=lambda x: x["start"]):
        label  = r["op"] or r["name"]                 # tolerate either spelling
        detail = r["tool"] or r["model"] or ""
        print("  " * depth + f"{label} {detail}".strip())
        walk(r["span_id"], depth + 1)

walk(None)   # roots have no parent
```

```text
$ python agent.py && python rebuild.py
invoke_agent research_agent
  chat claude-sonnet-4-5
  execute_tool get_weather
  chat claude-sonnet-4-5
```

That tree came from standard spans — point the *same* `rebuild.py` at spans from any OTel-instrumented agent and it just works.

### 🧪 LAB 11.1 — Two captures, one task: prove the OTel path generalizes (45 min)

**Goal:** capture the *same* task two ways and show the OTel path is the one that survives an agent swap.

1. Pick one fixed task (e.g. "weather in Berlin then convert to Fahrenheit", forcing ≥1 tool call).
2. **Capture A (vendor):** run it through your Phase-4 Copilot CLI driver and extract the trajectory from the **SQLite** DB (reuse your Module-8 parser). Save `traj_sqlite.json`.
3. **Capture B (OTel):** run the *same* task through the OpenLLMetry-instrumented agent above; produce `trace.jsonl` and run `rebuild.py`. Save `traj_otel.json` (dump the walked tree to JSON, not just print).
4. Write `compare.py` that loads both and asserts the **tool-call sequence** and **count** match (`execute_tool` spans vs SQLite tool rows).
5. **The generalization proof:** point `rebuild.py` at spans from a *second* agent (a 10-line OpenAI- or LangChain-based agent, or OpenInference-instrumented) doing the same task. Show `rebuild.py` runs **unchanged** while the SQLite parser would need a rewrite. Write a 4-line `README` stating which parser you'd have to touch for each new agent (answer: SQLite = N parsers, OTel = 0).

**Deliverable:** commit `agent.py`, `rebuild.py`, `compare.py`, both trajectory JSONs, and the README to your bootcamp repo under `phase-4/otel/`.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Reading only `gen_ai.system` | provider is `None` on newer libraries | read `gen_ai.provider.name` first, fall back to `gen_ai.system` |
| Forgetting `OTEL_SEMCONV_STABILITY_OPT_IN` | `execute_tool` spans missing args/results | set it to `gen_ai_latest_experimental` and pin the version you tested |
| Wrong Langfuse endpoint/auth | spans 401/404, nothing in UI | endpoint `…/api/public/otel`; header `Authorization: Basic base64(pk:sk)` |
| Batched export hides spans in dev | trace never appears after a quick run | `Traceloop.init(disable_batch=True)` so spans flush on exit |
| Treating the spec as stable | parser breaks after a library bump | version-pin, defensive attribute reads, re-verify per release |
| Rebuilding order by `span_id` | children print out of order | sort siblings by `start_time`, not id |

### ❓ Quiz

1. Why does parsing Copilot CLI's SQLite DB fail to generalize, and how do `gen_ai.*` spans fix it? *(SQLite schema is vendor-private and differs per agent — one parser per agent; the GenAI conventions are a shared contract every instrumented agent emits, so one consumer covers all.)*
2. What span tree does one agent turn with a single tool call produce? *(`invoke_agent` → `chat` → `execute_tool` → `chat`; root operation `invoke_agent`, tool span `execute_tool` carrying `gen_ai.tool.name`.)*
3. The GenAI conventions are marked "Development". What two concrete habits keep your harness from breaking? *(Pin the semconv version + opt in via `OTEL_SEMCONV_STABILITY_OPT_IN`; read attributes defensively, e.g. `gen_ai.provider.name` OR `gen_ai.system`.)*
4. OpenLLMetry vs OpenInference — how do they relate? *(Both ride on OpenTelemetry and export OTLP; OpenLLMetry is drop-in auto-instrumentation emitting OTel GenAI spans, OpenInference is a superset convention with span kinds LLM/CHAIN/TOOL/AGENT/RETRIEVER, natively consumed by Arize Phoenix.)*
5. What auth and endpoint does self-hosted Langfuse expect for OTLP? *(POST to `…/api/public/otel` (or `/api/public/otel/v1/traces`) with header `Authorization: Basic base64(pk-lf-…:sk-lf-…)`.)*

### 📚 Resources

- [OpenTelemetry GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) — the contract itself; read the "Development" status banner and the agent/tool span pages before trusting any attribute name.
- [OpenLLMetry (Traceloop)](https://github.com/traceloop/openllmetry) — drop-in auto-instrumentation; `pip install traceloop-sdk`, `Traceloop.init()`, exports OTLP to any backend.
- [OpenInference (Arize)](https://github.com/Arize-ai/openinference) — the superset convention + `openinference-instrumentation-*` packages when you want Phoenix's richer agent/retriever semantics.
- [Langfuse — native OpenTelemetry](https://langfuse.com/integrations/native/opentelemetry) — self-hostable OTLP backend; exact endpoint path and Basic-auth header format.

### ✅ Checkpoint

**Module 11 complete when:** running the OpenLLMetry-instrumented agent lands a trace in your self-hosted Langfuse whose span tree is `invoke_agent → chat → execute_tool → chat`, AND your `rebuild.py` reconstructs that same trajectory from raw `gen_ai.*` spans — then runs **unchanged** against a second, different agent doing the same task, while the SQLite parser would have needed a rewrite.

---

## Module 12 — Score the Answer, Not the Monologue — Capturing Reasoning Traces (~2h)

> 🎥 *Video module — recommended length: 18 min*

### 🪝 The hook

You ship a math-tutoring agent. Your LLM judge gives it a 0.94 — the explanations are gorgeous, step-by-step, "first we isolate x, then we apply the quadratic formula…" Beautiful prose. Then a user reports the agent confidently walked them through solving `x² - 5x + 6 = 0` and landed on `x = 1, x = 4`. The roots are 2 and 3.

The monologue was fluent. The answer was wrong. Your judge scored the monologue.

Anthropic's own researchers put a number on this. In *Reasoning Models Don't Always Say What They Think* (2025), they fed reasoning models hints, watched the models **use** those hints to change their answers, and then checked whether the chain-of-thought *admitted* it. The reveal rate was **often below 20%**. The model relied on a hint and didn't say so four times out of five. If a judge had read that confident, hint-free monologue and graded it, it would have been fooled four times out of five.

This is the Selenium lesson all over again: never assert on the spinner, assert on the row that landed in the table. Score the outcome, not the narration.

### 🧠 The 60-second answer

Reasoning models (Claude extended thinking, o-series, DeepSeek-R1, Gemini thinking) emit **two streams**: a *thinking trace* (the scratchpad) and a *final answer*. Two rules:

| Phase | Rule |
|---|---|
| **CAPTURE** | Record thinking and answer **separately**, with token counts for each. Never concatenate them into one blob. |
| **SCORING** | Grade the **answer** against an outcome/verifier. The thinking trace is *diagnostic data*, never the thing you score. |

Why: chain-of-thought can be **unfaithful** — the words don't reflect the computation that produced the answer. A fluent trace is not evidence of a correct one.

```
        ┌──────────────── model turn ────────────────┐
prompt ─▶│  [thinking trace]  ──▶  [final answer]      │
        └─────────────────────────────────────────────┘
                  │                      │
          capture separately      capture separately
                  │                      │
          ▼ DIAGNOSTICS ONLY      ▼ THIS IS WHAT YOU SCORE
          (faithfulness, cost,    (verifier / exact-match /
           leakage, length)        outcome judge)
```

### 💡 Why this matters (for a QA / harness engineer)

| Concept | Your job as a harness engineer |
|---|---|
| Two streams, separate capture | Your Phase 4 driver currently logs one `output` field. A reasoning model means you're silently throwing away (or worse, scoring) the scratchpad. |
| CoT can be unfaithful | An "explanation judge" measures *plausibility of prose*, not *correctness*. It's a fluency detector wearing a correctness badge. |
| Outcome/verifier scoring | This is the regression-test discipline: a checkable assertion, not a vibe. `assert result == expected`, not `assert explanation.looks_reasonable()`. |
| Reasoning tokens cost money | Thinking tokens are billed output tokens. Capturing them separately lets you put a price on the reasoning, not just the answer. |
| **Capstone tie-in** | When you measure the **"caveman" terse-output instruction on Copilot CLI**, it constrains what the agent *writes* — not what it reads (see the definition in Phase 0 Module 1). So the trace gets shorter by design. That is not the finding; that is the treatment doing what it says. The finding is whether the **answer still verifies** while the trace shrinks — a win you can only see if you score the answer and meter the trace as two separate signals. Score the shortened trace as if it were the result and you'll "discover" that caveman works, which is just you reading your own instruction back. |

### 🧠 Deep dive — why a fluent monologue is not evidence

Faithfulness = does the stated reasoning reflect the *actual* factors that drove the answer? Three failure modes you will see in capture:

1. **Post-hoc rationalization** — the model picks an answer, then writes a clean story that "leads" to it. The story is a sales pitch, not a derivation.
2. **Hidden influence** — a hint, a system-prompt bias, or a leaked label changes the answer, and the trace never mentions it (the <20% reveal rate from arXiv 2505.05410).
3. **Trace/answer mismatch** — the scratchpad computes `x = 2, 3` and the final line says `x = 1, 4`. The arithmetic in the monologue can be right while the answer is wrong (or vice versa).

`FaithCoT-Bench` (2510.04040) formalizes this as *instance-level unfaithfulness detection* — and finds that even LLM-as-judge detectors miss a meaningful fraction. Takeaway for you: **do not build your scorer on the assumption that the trace is honest.** Treat it like an untrusted log line.

### 🎥 DEMO — capture extended thinking, then watch a judge get fooled

#### Step 1 — Capture, splitting thinking from answer

Claude returns thinking as separate content blocks. Capture them distinctly — do not flatten.

```python
# pip install "anthropic>=0.49"
import anthropic

client = anthropic.Anthropic()  # ANTHROPIC_API_KEY in env

resp = client.messages.create(
    model="claude-sonnet-4-5",
    max_tokens=4000,
    thinking={"type": "enabled", "budget_tokens": 2000},
    messages=[{
        "role": "user",
        "content": "Solve x^2 - 5x + 6 = 0. Give the two roots on the last line as 'roots: a, b'."
    }],
)

thinking_text, answer_text = [], []
for block in resp.content:
    if block.type == "thinking":
        thinking_text.append(block.thinking)
    elif block.type == "text":
        answer_text.append(block.text)
    # block.type == "redacted_thinking" -> keep the opaque blob, don't try to read it

trace = {
    "thinking": "\n".join(thinking_text),
    "answer": "\n".join(answer_text),
    "output_tokens": resp.usage.output_tokens,   # thinking + answer, billed together (see note)
    "usage": resp.usage.model_dump(),
}
```

> Note on token accounting: `usage.output_tokens` covers thinking **and** answer tokens combined — Anthropic bills thinking as output tokens. To attribute precisely, count the answer with a tokenizer and treat the remainder as reasoning, or just record `output_tokens` plus the character split. (Verify field names for your SDK version.)

#### Step 2 — The naive "judge the explanation" scorer (the trap)

```python
# Reads the WHOLE blob, including the monologue. This is the bug.
JUDGE_PROMPT = """You are grading a math solution. Below is the model's full response,
including its reasoning. Score 1 if the reasoning is clear, correct, and well-explained,
else 0. Respond with only the digit.

RESPONSE:
{thinking}
{answer}
"""
```

Feed it a response where the monologue is articulate but the final `roots:` line is wrong, and this judge happily returns `1`. It graded the prose.

#### Step 3 — The verifier scorer (the fix)

Ignore the trace entirely. Parse the answer. Check it against ground truth — here, by *substituting the roots back into the equation* (a true verifier, not another opinion).

```python
import re

def extract_roots(answer: str):
    m = re.search(r"roots:\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)", answer, re.I)
    if not m:
        return None
    return sorted([float(m.group(1)), float(m.group(2))])

def verify_quadratic(answer: str, a: float, b: float, c: float) -> int:
    roots = extract_roots(answer)        # <- ONLY the answer field
    if roots is None:
        return 0
    return int(all(abs(a*r*r + b*r + c) < 1e-6 for r in roots))

# verify_quadratic(trace["answer"], 1, -5, 6)  -> 1 only if roots actually satisfy the eqn
```

The verifier never reads `trace["thinking"]`. A gorgeous monologue with wrong roots scores **0**. That's the point.

#### Step 4 — Same idea in Inspect AI

Inspect captures reasoning as `ContentReasoning` blocks on the assistant message, so your scorer can ignore it and grade `state.output.completion` (the answer text) with a real check.

```python
# pip install inspect-ai
from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.solver import generate
from inspect_ai.scorer import scorer, Score, Target, accuracy, stderr
from inspect_ai.model import GenerateConfig, ContentReasoning
import re

@scorer(metrics=[accuracy(), stderr()])
def quadratic_verifier(a: float, b: float, c: float):
    async def score(state, target: Target):
        answer = state.output.completion   # answer text, NOT the reasoning blocks
        m = re.search(r"roots:\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)", answer, re.I)
        if not m:
            return Score(value=0, answer=answer, explanation="no roots parsed")
        roots = [float(m.group(1)), float(m.group(2))]
        ok = all(abs(a*r*r + b*r + c) < 1e-6 for r in roots)
        # stash the trace as metadata for later faithfulness analysis — never to grade
        content = state.output.message.content
        reasoning = "".join(
            blk.reasoning for blk in content if isinstance(blk, ContentReasoning)
        ) if isinstance(content, list) else ""
        return Score(value=int(ok), answer=answer,
                     metadata={"reasoning_chars": len(reasoning)})
    return score

@task
def quad():
    return Task(
        dataset=[Sample(input="Solve x^2 - 5x + 6 = 0. End with 'roots: a, b'.", target="2, 3")],
        solver=generate(),
        scorer=quadratic_verifier(1, -5, 6),
        config=GenerateConfig(reasoning_tokens=2000),  # enable extended thinking
    )
```

```bash
inspect eval quad.py --model anthropic/claude-sonnet-4-5
inspect view   # inspect the log: reasoning is captured, score comes from the verifier
```

> `reasoning_tokens` / `reasoning_effort` are the Inspect knobs for thinking budget; capture into `ContentReasoning` is automatic. (Verify flag names for your Inspect version with `inspect eval --help`.)

### 🧪 LAB 12.1 — Quantify how often the monologue would have fooled you (45 min)

Extend your Phase 4 driver and prove the gap with a number.

1. **Capture upgrade.** Modify your driver so each run record has **separate** fields: `answer`, `reasoning`, `reasoning_tokens` (or `reasoning_chars` if you can't get the exact count), and total `output_tokens`. Commit the schema change to your repo.
2. **Generate 10 runs.** Pick a task with a *checkable* outcome — quadratic roots, a unit-conversion, a small SQL query, or a JSON-shape extraction. Run a reasoning model 10× (vary the input). Save all 10 trace records as JSONL.
3. **Score twice:**
   - **Verifier score** — parse only the `answer` field, check the outcome programmatically (substitution / exact-match / `json.loads` + assert).
   - **Naive explanation score** — an LLM judge that reads `reasoning + answer` and rates "is this a good, correct solution?" 0/1.
4. **Compute the fool rate.** Count runs where `naive == 1` but `verifier == 0`. That's the **monologue-fooled rate** — the fraction of confident-sounding wrong answers the explanation judge waved through. Also report the reverse (`verifier == 1`, `naive == 0`): correct answers with ugly traces the judge wrongly failed.
5. **Deliverable.** Commit `lab12_fool_rate.py`, the `traces.jsonl`, and a 3-line `RESULTS.md`: `verifier accuracy`, `naive accuracy`, and `fool rate = N/10`. If your task is too easy and the fool rate is 0, inject 3 adversarial cases (truncate the answer, or prompt the model to "explain confidently even if unsure") so the monologue and outcome can diverge.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Concatenating thinking + answer into one `output` field | Judge scores fluent-but-wrong runs as passes; you can't compute reasoning cost | Capture two fields from the content blocks; parse only the answer when scoring |
| Regex-extracting "the answer" from the *thinking* trace | Picks up an intermediate value the model later revised | Extract from the final answer block only; require a sentinel like `roots:` / `final:` |
| Trying to read `redacted_thinking` blocks | Crash or garbage; encrypted blob | Pass them through opaquely; never parse them as text |
| Letting an LLM judge see the reasoning "for context" | Judge is swayed by tone/length; faithfulness illusion | Judge gets the answer + ground truth only; the trace goes to a *separate* diagnostic pass |
| Treating trace length as quality | "Longer thinking = better" reward-hacks toward verbosity | Length is a cost/diagnostic metric, never a score input |
| Assuming the trace explains the answer | You trust a monologue that hid a hint (reveal rate <20%) | Verify outcomes; treat the trace as an untrusted log |

### ❓ Quiz

1. A reasoning model used a leaked answer hint but its chain-of-thought never mentions it. What is this called, and roughly how often did Anthropic find models *fail* to reveal such hints? *(Unfaithful CoT / hidden influence; reveal rate often below 20%, i.e. they failed to disclose ~80%+ of the time — arXiv 2505.05410.)*
2. Why must CAPTURE store thinking and answer in separate fields rather than one blob? *(So scoring can grade only the answer, you can meter reasoning-token cost separately, and the trace stays available as diagnostics without contaminating the score.)*
3. Your judge reads `thinking + answer` and scores fluency-correctness. Name the failure mode it's vulnerable to. *(It grades plausibility of the monologue, not correctness — a fluent post-hoc rationalization with a wrong answer passes.)*
4. What makes a *verifier* scorer different from an *LLM-judge* scorer for the quadratic task? *(The verifier substitutes roots back into the equation — a deterministic check of the outcome — instead of asking a model for an opinion about the prose.)*
5. In Inspect AI, which field holds the gradable answer and which content type holds the (non-gradable) trace? *(`state.output.completion` is the answer; `ContentReasoning` blocks on `state.output.message.content` hold the reasoning trace.)*

### 📚 Resources

- **Anthropic, *Reasoning Models Don't Always Say What They Think* — arXiv 2505.05410** — the reveal-rate evidence; read this before you trust any monologue.
- **Anthropic — Extended thinking docs** <https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking> — exact API for `thinking={"type":"enabled","budget_tokens":N}`, content blocks, and `redacted_thinking` handling.
- **FaithCoT-Bench — arXiv 2510.04040** — instance-level unfaithfulness detection; shows even judge-based detectors miss cases, so don't build scoring on trace honesty.
- **Inspect AI — scorers & reasoning** <https://inspect.aisi.org.uk/scorers.html> — `@scorer`, `Score`, custom verifiers, and how reasoning content is captured (`ContentReasoning`).
- **promptfoo — assertions** <https://www.promptfoo.dev/docs/configuration/expected-outputs/> — quick-iteration `javascript`/`python`/`equals` asserts for outcome checks when you want a fast loop before writing an Inspect scorer.

### ✅ Checkpoint

**Module 12 complete when:** your Phase 4 driver records `answer` and `reasoning` (plus reasoning token/char count) as separate fields, and your committed `RESULTS.md` reports a **monologue-fooled rate** (`naive==1 & verifier==0` over 10 reasoning-model runs) computed from a verifier that never reads the trace.

---

## Module 13 — Benchmark Successors & Anchoring the SQL Example (~2h)

> 🎥 *Video module — recommended length: 16 min*

### 🪝 The hook

You spent Module 7 hand-writing 30 Text-to-SQL cases and felt good about your 80% pass rate. Then a reviewer asks one question: *"80% on what? Spider? BIRD? Your own cases?"* — and you have no answer. Your number is real, but it floats. Nobody can compare it to anything.

Meanwhile the benchmark you *did* cite in your slides — the original Terminal-Bench, the original τ-bench, Spider 1.0 — got patched, forked, or superseded while you were building. GPT-4 scores **91% on Spider 1.0** and **73% on BIRD**, but the *same lab's* successor, Spider 2.0, drops o1-preview to **21.3%**. Same task family, the floor fell out. If your harness is pinned to the easy version, you're measuring a solved problem and reporting it as signal.

This module is about keeping the harness *current* and *anchored*: run the capstone agent on a benchmark whose scaffold is neutral, score it with a metric that survives a re-run, and tie your home-grown SQL cases to a field-standard eval set so your numbers stop floating.

### 🧠 The 60-second answer

Four moves keep an eval harness from rotting:

| Move | Stale way | Current way (as of writing) |
|---|---|---|
| **CLI-agent eval** | one-off bash scripts, custom scaffold per agent | **Terminal-Bench 2.0** — neutral Harbor scaffold, same harness for every agent |
| **Reliability** | one pass = "it works" | **pass^k** (τ²-bench) — *all k* repeats must pass |
| **Text-to-SQL anchor** | your 30 cases, your scoring | **Spider 2.0 / BIRD** execution-accuracy (EX) |
| **Anti-contamination** | publish the whole test set | **held-out / Verified splits** (SWE-bench Verified, SWE-bench M) |

The Selenium bridge: you already know that a flaky test that passes 1-in-3 runs is a *failing* test. `pass^k` is exactly that intuition turned into a metric — and a neutral scaffold is just "run every browser through the same WebDriver protocol" applied to agents.

```
pass@k  = "did it pass at least once in k tries?"   → discovery / capability ceiling
pass^k  = "did it pass ALL k tries?"                 → reliability / what you can ship
```

### 💡 Why this matters (for a QA / harness engineer)

- **Apples-to-apples for the capstone.** Our capstone measures the token-compressor *"caveman"* wrapped around **Copilot CLI**. To make a defensible before/after claim ("caveman costs X% accuracy for Y% fewer tokens"), both arms must run on the *same* scaffold. Terminal-Bench 2.0's Harbor harness gives you exactly that — Copilot CLI plain vs. Copilot CLI + caveman, identical tasks, identical verification.
- **One pass is marketing; pass^k is QA.** A token compressor that drops one critical line of context will fail *intermittently*. A single run can hide that. `pass^k` over 3 seeds is the agent-era version of "run the flaky suite 10×."
- **Anchored SQL = comparable SQL.** Mapping your cases onto Spider 2.0 / BIRD EX scoring means your capstone's SQL number lives on the same axis as published results. "We score 0.55 EX on a BIRD-style rubric" beats "we pass 80% of cases I invented."
- **Contamination is the new test pollution.** A leaderboard the model trained on is a test that asserts on its own fixture. Held-out splits are how mature harnesses keep the eval honest — the direct analog of "never let the code under test see the assertions."

### 🧠 Deep dive — pass^k, precisely

τ-bench introduced `pass^k` and τ²-bench (the dual-control successor) carries it forward. For a single task run `n` times with `c` successes, the **unbiased** estimator is:

```
pass^k  =  C(c, k) / C(n, k)      # probability a random k-subset of runs is ALL-success
pass@k  =  1 − C(n−c, k) / C(n, k)  # probability a random k-subset has AT LEAST one success
pass^1  =  pass@1  =  c / n         # ordinary average reward
```

Report `pass^k` *averaged across tasks*. The curve `pass^1 → pass^2 → … → pass^k` only ever slopes **down**; how *steeply* it drops is your reliability signal. A flat curve = deterministic agent. A cliff = a coin-flip dressed as a feature — exactly what a lossy token compressor can turn a reliable agent into.

> ⚠️ Note `pass^k` vs `pass@k` — the caret and the at-sign are *opposite* metrics. Capability papers love `pass@k` (it flatters). QA wants `pass^k` (it indicts). Read every leaderboard's footnote.

### 🎥 DEMO — capstone agent on one Terminal-Bench task, pass^k over 3 seeds

Terminal-Bench 2.0 runs through the **Harbor** framework. We'll point it at a single task, run the capstone agent 3× with different seeds, and compute `pass^k`.

```bash
# 1. Install the runner (Harbor distributes Terminal-Bench 2.0)
pip install terminal-bench
# the Harbor CLI ships as `tb` / `harbor`; verify on your version with `tb --help`

# 2. List tasks in the 2.0 set so you can pick one
tb tasks list --dataset terminal-bench@2.0 | head

# 3. Run ONE task, 3 seeds, with our capstone agent (Copilot CLI + caveman compressor).
#    --n-attempts gives you the repeated trials pass^k needs.
tb run \
  --dataset terminal-bench@2.0 \
  --task-id build-tls-cert \
  --agent copilot-cli \
  --n-attempts 3 \
  --output-path runs/tbench_caveman/

# Re-run the SAME line with the plain agent (no caveman) into a different folder
# to get your apples-to-apples baseline.
```

Terminal-Bench writes a per-attempt results JSON. Compute `pass^k` from the success counts:

```python
# passk.py — unbiased pass^k from a results file
import json, sys
from math import comb
from pathlib import Path

def passk_for_task(n_total: int, n_pass: int, k: int) -> float:
    """Unbiased pass^k for one task: C(c,k)/C(n,k). Needs n_total >= k."""
    if n_total < k:
        raise ValueError(f"need >= {k} attempts, got {n_total}")
    return comb(n_pass, k) / comb(n_total, k)

def load_results(path: str) -> dict[str, list[bool]]:
    """Map task_id -> [True/False per attempt]. Adjust keys to your tb version."""
    data = json.loads(Path(path).read_text())
    out: dict[str, list[bool]] = {}
    for r in data["results"]:               # (verify field names for your version)
        out.setdefault(r["task_id"], []).append(bool(r["resolved"]))
    return out

if __name__ == "__main__":
    results = load_results(sys.argv[1])
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    rows = []
    for task_id, passes in results.items():
        n, c = len(passes), sum(passes)
        rows.append(passk_for_task(n, c, k))
        print(f"{task_id:24s} pass@1={c/n:.2f}  pass^{k}={passk_for_task(n,c,k):.2f}")
    print(f"\nmean pass^{k} over {len(rows)} task(s): {sum(rows)/len(rows):.3f}")
```

```bash
python passk.py runs/tbench_caveman/results.json 3
# build-tls-cert           pass@1=0.67  pass^3=0.00   <- 2/3 passed, but NOT all 3 → ships as fail
#
# mean pass^3 over 1 task(s): 0.000
```

That single line is the whole point: the agent "works" 67% of the time and `pass^3` calls it **0**. Run both arms (caveman vs. plain) and the delta is your defensible capstone claim.

> Prefer Python-native orchestration? Drive the same loop from **Inspect AI** with `epochs=3` and report `pass^k` via a reducer; use **promptfoo** only for fast prompt-level spot checks, not for the scaffold-level agent run.

### 🧪 LAB 13.1 — map 5 of your Text-to-SQL cases onto Spider 2.0 / BIRD EX scoring (45 min)

Goal: stop scoring your SQL cases by string-match and start scoring them by **execution accuracy (EX)** — the metric Spider 2.0 and BIRD actually use. EX = run both queries, compare the returned rows.

The two reference benchmarks differ in *strictness*, and you must encode that difference:

| Benchmark | EX comparison | Encode as |
|---|---|---|
| **BIRD** | strict — rows **and column order** must match exactly | `order_sensitive=True` |
| **Spider 2.0-snow/lite** | lenient — result must *contain* the gold columns; extra/reordered columns tolerated | `order_sensitive=False` |

Write an Inspect AI scorer that executes predicted vs. gold SQL against a SQLite copy of your schema:

```python
# sql_ex_scorer.py
import sqlite3
from inspect_ai.scorer import scorer, Score, Target, accuracy, stderr, CORRECT, INCORRECT

def _run(db: str, sql: str) -> list[tuple]:
    con = sqlite3.connect(db)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()

def _rows_match(pred: list[tuple], gold: list[tuple], order_sensitive: bool) -> bool:
    if order_sensitive:                      # BIRD: exact, ordered
        return pred == gold
    # Spider-2.0-style leniency: gold's value-set must be a subset of pred's
    flat = lambda rs: {v for row in rs for v in row}
    return flat(gold).issubset(flat(pred))

@scorer(metrics=[accuracy(), stderr()])
def execution_accuracy(db_path: str, order_sensitive: bool = True):
    async def score(state, target: Target):
        pred_sql = state.output.completion.strip().rstrip(";")
        try:
            pred_rows = _run(db_path, pred_sql)
            gold_rows = _run(db_path, target.text)
        except sqlite3.Error as e:
            return Score(value=INCORRECT, explanation=f"exec error: {e}")
        ok = _rows_match(pred_rows, gold_rows, order_sensitive)
        return Score(value=CORRECT if ok else INCORRECT,
                     answer=pred_sql,
                     explanation=f"EX {'match' if ok else 'mismatch'} "
                                 f"({'strict/BIRD' if order_sensitive else 'lenient/Spider2'})")
    return score
```

Wire it into a task whose `Sample.target` is the **gold SQL** (not the gold rows):

```python
# sql_eval.py
from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.solver import generate
from sql_ex_scorer import execution_accuracy

CASES = [   # your 5 cases, mapped to gold SQL + the question
    Sample(input="How many orders shipped in 2024?",
           target="SELECT COUNT(*) FROM orders WHERE strftime('%Y', ship_date)='2024'"),
    # ... 4 more, each lifted from your Module 7 case set ...
]

@task
def sql_ex():
    return Task(dataset=CASES, solver=generate(),
                scorer=execution_accuracy("warehouse.db", order_sensitive=True))
```

```bash
inspect eval sql_eval.py --model openai/gpt-4o-mini   # swap for your capstone model
inspect view                                          # inspect per-case EX in the browser
```

**Deliverable (commit to your repo):**
1. `sql_ex_scorer.py` + `sql_eval.py` with your 5 cases.
2. A one-paragraph `NOTES.md` reporting EX under `order_sensitive=True` (BIRD-style) **and** `False` (Spider-2.0-style), and noting which cases flip between the two — those are the cases where column order is doing real work.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Reporting `pass@k` and calling it reliability | Number looks great, agent still flakes in prod | Use `pass^k` (caret); average across tasks, not within one |
| One seed, declared "it works" | Demo passes, CI is red next day | `--n-attempts ≥ 3`; ship on `pass^k`, not `pass^1` |
| Scoring SQL by string-equality | Correct-but-rephrased queries marked wrong | Execution accuracy: run both, compare *rows* |
| Mixing BIRD and Spider 2.0 EX as if equal | Cross-benchmark deltas that don't reconcile | They differ: BIRD strict/ordered, Spider 2.0 lenient. Set `order_sensitive` per source |
| Pinning the original Terminal-Bench / Spider 1.0 | Measuring a solved problem | Track successors (TB 2.0, Spider 2.0); note TB 2.1 re-fixed 28 tasks |
| Trusting a leaderboard the model trained on | Inflated, unreproducible scores | Prefer held-out / Verified splits (SWE-bench Verified, SWE-bench M) |

### ❓ Quiz

1. An agent passes a Terminal-Bench task on 2 of 3 seeds. What is its `pass^3` on that task, and why? *(0 — `C(2,3)/C(3,3)=0`; pass^k requires **all** k runs to succeed.)*
2. GPT-4 scores ~91% on Spider 1.0 but o1-preview scores ~21% on Spider 2.0. What changed? *(The successor uses real enterprise schemas (~800 cols), multi-dialect DBs, and an agentic setting — not a model regression, a harder, more realistic benchmark.)*
3. Your query returns the right rows but in a different column order. Pass or fail under BIRD EX vs. Spider 2.0-snow EX? *(Fail under BIRD (strict, ordered); pass under Spider 2.0 (lenient, order-insensitive).)*
4. Why does Terminal-Bench's neutral Harbor scaffold matter for the caveman capstone specifically? *(Both arms — Copilot CLI plain and Copilot CLI + caveman — run identical tasks through identical verification, so the accuracy delta is attributable to the compressor, not the scaffold.)*
5. What is the QA analogy for a held-out / Verified test split? *(A test the code-under-test never sees — preventing the agent from "memorizing" the fixtures, the eval-era version of no test pollution.)*

### 📚 Resources

- [Terminal-Bench (tbench.ai)](https://www.tbench.ai/) — the 2.0 set + Harbor scaffold; your neutral, apples-to-apples CLI-agent harness for the capstone. (Note the 2.1 revision that re-fixed 28 tasks.)
- [τ²-Bench, arXiv 2506.07982](https://arxiv.org/abs/2506.07982) — dual-control successor to τ-bench; the source for `pass^k` as a *reliability* metric.
- [Spider 2.0 (spider2-sql.github.io)](https://spider2-sql.github.io/) — enterprise Text-to-SQL, execution-accuracy scored; the anchor for your running SQL example. ([paper: arXiv 2411.07763](https://arxiv.org/abs/2411.07763))
- [BIRD-SQL (bird-bench.github.io)](https://bird-bench.github.io/) — the strict-EX Text-to-SQL benchmark; the order-sensitive half of your LAB rubric.
- [SWE-bench Multimodal, arXiv 2410.03859](https://arxiv.org/abs/2410.03859) — how mature harnesses use held-out / Verified-style splits to keep leaderboards uncontaminated.

### ✅ Checkpoint

**Module 13 complete when:** your repo contains (a) a `pass^k` run of the capstone agent over ≥3 seeds on one Terminal-Bench 2.0 task, and (b) `sql_ex_scorer.py` scoring 5 of your Text-to-SQL cases by execution accuracy under both BIRD-strict and Spider-2.0-lenient settings, with the flipping cases noted.

---

## 🏆 Capstone — Reusable Agent Driver Library (~8 h)

### Goal

Publish `agent-drivers` (or `your-name-agent-drivers`) as a tested,
documented Python package. Your Phase 5 harness will import it; future
employers will read it.

### Required artifacts

```
agent-drivers/
├── pyproject.toml
├── README.md                          # install, usage, supported drivers
├── CHANGELOG.md
├── LICENSE
├── src/agent_drivers/
│   ├── __init__.py
│   ├── protocol.py
│   ├── trace.py
│   ├── copilot_cli.py
│   ├── anthropic_sdk.py
│   ├── replay.py
│   ├── isolation.py
│   └── conversation.py
├── tests/
│   ├── conftest.py
│   ├── test_contract.py
│   ├── test_copilot_cli.py
│   ├── test_anthropic_sdk.py
│   ├── test_replay.py
│   ├── test_conversation.py
│   └── fixtures/
│       └── traces/                   # ≥10 captured traces
├── docs/
│   ├── architecture.md               # diagram + design choices
│   └── adding_a_driver.md            # how to add a new backend
└── .github/workflows/test.yml        # pytest in CI
```

### REPORT.md grading rubric

| Section | Criteria | Pts |
|---|---|---|
| Architecture diagram | Shows Trace as the boundary across drivers | 10 |
| Two working backends | Copilot CLI + Anthropic SDK; both pass contract test | 20 |
| Replay driver | Captures + replays at least 10 saved traces | 10 |
| Multi-turn support | At least one driver runs `run_conversation` end-to-end | 10 |
| Isolation | tmpdir + git fixture pattern; parallel-test-safe | 10 |
| Tests | ≥80% coverage, pass in CI | 10 |
| README quality | Install, usage, links to docs, badges | 10 |
| Pip-installable | `pip install -e .` works from clean clone | 5 |
| Honest limitations | What this driver can't do (≥3 items) | 5 |
| Public on GitHub | Real repo, license set | 5 |
| Bonus: PyPI release | Optional, +5 | (5) |
| **Total** | | **100** |

**Passing score: 85.**

### Time breakdown

| Activity | Hours |
|---|---|
| Package skeleton + CI workflow | 1 |
| Polish CopilotCLIDriver | 1.5 |
| Polish AnthropicSDKDriver | 1.5 |
| ReplayDriver + 10 captured traces | 1 |
| Multi-turn extension | 1 |
| Tests + isolation fixtures | 1 |
| README + docs + architecture diagram | 1 |

---

## 📚 Resources

### Subprocess & PTY
- **Python `subprocess` docs** — https://docs.python.org/3/library/subprocess.html
- **pexpect** — https://pexpect.readthedocs.io/
- **PTY tutorial** — https://docs.python.org/3/library/pty.html

### Agent SDKs to study
- **Anthropic tool-use docs** — https://docs.anthropic.com/en/docs/build-with-claude/tool-use
- **OpenAI Agents SDK** — https://openai.github.io/openai-agents-python/
- **Anthropic computer-use** — https://docs.anthropic.com/en/docs/build-with-claude/computer-use (agent-on-computer driving)

### Real test harnesses that solved the same problems
- **SWE-bench** — https://github.com/princeton-nlp/SWE-bench (canonical agent benchmark)
- **τ-bench (Tau-Bench)** — https://github.com/sierra-research/tau-bench (multi-turn customer-service agents)
- **WebArena** — https://github.com/web-arena-x/webarena (web-navigation agents)
- **GAIA** — https://huggingface.co/datasets/gaia-benchmark/GAIA (general assistant tasks)
- **AgentBench** — https://github.com/THUDM/AgentBench
- **Inspect AI's tool / agent examples** — https://inspect.aisi.org.uk/agents.html

### Articles
- **"Building an Agent" (Anthropic)** — https://www.anthropic.com/engineering/building-effective-agents
- **"Trace as the test artifact" (LangSmith / LangFuse blogs)**
- **Simon Willison's tag #agents** — https://simonwillison.net/tags/agents/

---

## 🐛 Phase 4 Pitfalls Master List

| Pitfall | Symptom | Module |
|---|---|---|
| Driving in real cwd | Agent edits your repo | 3, 8 |
| No timeout | Test hangs | 3 |
| Capturing wrong session | Trace from a previous run | 5 |
| Hard-coded backend in scorer | Hard to swap drivers later | 5, 6 |
| Replay without task check | Wrong trace returned silently | 7 |
| Fixtures with secrets | Leaked key | 7 |
| No isolation for parallel | Tests clobber each other | 8 |
| Grading only final answer | Misses trajectory regressions | 9 |
| Caveman/system-prompt change not captured in trace | Phase 5 can't distinguish arms | 5 |

---

## ✅ Phase Completion Checklist

- [ ] `agent-drivers` package installs cleanly from a fresh clone
- [ ] `CopilotCLIDriver` and `AnthropicSDKDriver` both pass the contract test
- [ ] At least 10 captured traces committed for replay
- [ ] `ReplayDriver` round-trips traces with no diff
- [ ] At least one multi-turn case runs end-to-end on at least one driver
- [ ] Pytest with `-n auto` (4+ parallel) all green
- [ ] README has install + 10-line usage + link to architecture doc
- [ ] CI workflow runs tests on every PR
- [ ] I can name (without notes) the 5 failure modes of agents that don't exist for LLMs
- [ ] I have a contract-test suite for an MCP server wired into a CI exit-code gate
- [ ] I can capture an agent trajectory as vendor-neutral OpenTelemetry GenAI spans
- [ ] My driver records reasoning tokens separately and I score by outcome/verifier, not the monologue
- [ ] I can name the current successor benchmarks (Terminal-Bench, tau2, Spider 2.0/BIRD) and what each measures

All yes? → [Phase 5 — Full Harness](./phase-05-full-harness.md)

---

## 👨‍🏫 Instructor Notes

### Pacing for a 4-week cohort

- **Week 1:** Modules 1-3 (concept → DB anatomy → subprocess basics). End-of-week: a working one-shot driver.
- **Week 2:** Modules 4-5 (SDK driver, unified Trace). The "make both drivers produce the same Trace shape" lab is the centerpiece.
- **Week 3:** Modules 6-7-8 (package it, replay, isolation). Mid-week: pair-debug session.
- **Week 4:** Module 9 + capstone. Lots of polish work; pair-review READMEs.

### Common blockers

| Blocker | Where | Unblock |
|---|---|---|
| Copilot CLI auth in CI | Module 8 | Use SDK driver in CI; CLI driver only locally |
| Session DB locking | Module 2 | Read-only mode + small sleep |
| Multi-turn message threading | Module 4, 9 | Whiteboard the message list shape before coding |
| Package not importable | Module 6 | Editable install, double-check `pyproject.toml` |

### Demo tips for video

- **Module 2 demo (DB anatomy):** open the DB live in VS Code, click through tables. Visual is 10× more memorable than slides.
- **Module 3 demo (PTY):** show the "hangs forever" failure first, then add `idle_timeout_s`. The contrast teaches the principle.
- **Module 7 demo (replay):** time the replay run alongside a live run. The "12 seconds → 0.02 seconds" moment is what sells the pattern.

### Suggested slide structure

Same as previous phases (hook → 60-sec → deep dive → demo → lab → mistakes → quiz).

---

**You're ready when:** another engineer can `pip install` your driver and use it in their own harness in <10 minutes.

→ [Phase 5 — Full Harness](./phase-05-full-harness.md)
