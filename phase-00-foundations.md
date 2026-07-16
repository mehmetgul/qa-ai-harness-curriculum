# Phase 0 — LLM & Agent Foundations

> **Bootcamp Phase 0** · 2–3 weeks · ~26.5 hours · 10 modules + capstone
> **Prereq:** can write a basic Python function · comfortable with terminal · GitHub account

---

## 👋 Welcome to Phase 0

Before you can test something, you have to **use it**. Phase 0 is your "use
the product" phase. By the end of this phase you will have called every
major LLM provider, seen them disagree with each other, watched the same
prompt produce different answers 10 times in a row, and triggered every
major class of LLM bug on purpose. That's the foundation for everything else.

### 🎯 What you'll be able to do at the end of this phase

- Call OpenAI, Anthropic, and Gemini APIs from Python with confidence
- Explain what tokens, context windows, temperature, top-p, function calling, streaming, and prompt caching actually do
- Compare LLM outputs across providers with cost / latency / token metrics
- Recognize all 8 common LLM bug classes in the wild
- Read any LLM/agent codebase and not get lost

### ⏱️ Time budget

| Modules | Hours |
|---|---|
| Module 1 — What an LLM actually is | 1 h |
| Module 2 — Setup (env + keys) | 1.5 h |
| Module 3 — Your first three-provider comparison | 2 h |
| Module 4 — Sampling parameters & determinism | 2 h |
| Module 5 — Structured outputs | 2 h |
| Module 6 — Tool / function calling | 3 h |
| Module 7 — Streaming & latency | 1.5 h |
| Module 8 — Prompt caching | 2 h |
| Module 9 — The 8-bug taxonomy | 3 h |
| Module 10 — Reasoning models & why eval changes | 1.5 h |
| **Capstone — Provider Comparison CLI** | 7 h |
| **Total** | **26.5 h** |

### 🧰 What to have open while learning

- Terminal
- VS Code with Python extension installed
- Browser tabs:
  - https://platform.openai.com/tokenizer (we'll use this in Module 1)
  - https://platform.openai.com/usage (track your spend)
  - https://console.anthropic.com/usage

---

## Module 1 — What an LLM Actually Is (~1 h)

> 🎥 *Video module — recommended length: 15 min*

### 🪝 The hook

Try this right now in your browser:
1. Open **https://platform.openai.com/tokenizer**
2. Paste this:
   ```
   The quick brown fox jumps over the lazy dog.
   ```
3. Count the tokens shown.

It's not 9 words → 9 tokens. It's probably 10. Why? Because LLMs don't see
"words" — they see **tokens**, which are subword units, and they don't
match human intuition.

That mismatch is the foundation of every weird LLM bug, every cost
surprise, and every test you'll write in this bootcamp.

### 🧠 The 60-second answer

An LLM is a **function**:

```
f(messages) → probability distribution over next token
```

It generates **one token at a time**, each conditioned on everything before
it. That's it. Everything else — chat, agents, function calling, RAG — is
plumbing around that single primitive.

You don't need to know how the function is computed (matrix multiplications
across transformer layers). You **do** need to know how to use it, what
breaks, and how to measure it. That's the QA job.

### 💡 Why a tester should care

| Fact about LLMs | What it means for your tests |
|---|---|
| Generates one token at a time | Streaming exists; latency has a "time to first token" metric |
| Probabilistic, not deterministic | Every test is statistical, not pass/fail |
| Trained on a snapshot of the internet | Knowledge cutoff matters; recent facts may be wrong |
| Token-based, not word-based | Your cost model lives in tokens, not characters |
| Output is *sampled* from a distribution | Same input → different output, even at "deterministic" settings |

### 🧠 DEEP DIVE (optional) — what's actually happening

If you want a 2-hour deep dive on the internals, watch:

→ **Andrej Karpathy, "Let's build GPT: from scratch"** (YouTube, free): https://www.youtube.com/watch?v=kCc8FmEb1nY

You don't need this for the bootcamp. But many learners say it's the
single video that made everything click.

### 🎥 DEMO — Tokens in action

Try these in the tokenizer:

1. `"hello world"` → 2 tokens
2. `"helloworld"` → 2 tokens (different split!)
3. `"def main(): return 0"` → 7 tokens
4. `"日本語"` → 3 tokens (one per character — non-English is expensive)
5. `"{ \"name\": \"Alice\" }"` → 7 tokens (JSON eats tokens fast)

**Observation:** code, JSON, and non-English text use **more tokens per
character** than English prose. English filler, by contrast, is cheap per token but
there's a *lot* of it — which is the opening for the tool you'll spend this bootcamp
measuring.

> ### 📌 What "caveman" is — the one definition
>
> You'll meet **caveman** in every phase from here on. It's the treatment in your
> capstone experiment, so pin down exactly what it is now:
>
> **caveman is an instruction file** (e.g. `caveman.instructions.md`) that tells an agent
> to answer in terse, telegraphic, caveman-speak — stripping polite filler, preamble, and
> restatement. You load it into the agent; you don't run it as a program.
>
> | | |
> |---|---|
> | **What it changes** | The agent's **output**: fewer words per turn, and often fewer turns |
> | **What it does NOT change** | Your prompt, the files it reads, or anything else going *in* |
> | **The claim under test** | It cuts output tokens (its author claims ~75%) |
> | **The risk under test** | Terseness might drop information the task needed — cheaper but wrong |
> | **Your measured variable** | Δ(token cost) **and** Δ(correctness), together and always |
>
> **Why the "does NOT change" row matters more than it looks:** caveman is loaded *into*
> the context window. It is physically incapable of compressing your input before the
> model reads it — it *is* part of that input. So any framing of caveman as squeezing
> context *before* the model thinks is simply wrong. It shapes what comes out, not what
> goes in.
>
> Hold onto that, because a sloppy version of this distinction is how benchmarks lie: if
> you don't know precisely which variable your treatment moves, you cannot design a
> control for it, and every number you publish afterwards is decoration.

That's why a tool like caveman targets the densest fluff first: English prose is where
the wasted tokens live.

### 🧪 LAB 1.1 — Tokenizer hunt (15 min)

Find:
- A string that's ~10 characters but >10 tokens
- A string that's ~100 characters but <20 tokens
- The token count of one of your own Python files (copy-paste in)

Save to `phase-0/lab-1.1-notes.md`.

### ❓ QUIZ

1. What does an LLM generate at each step? *(One token, conditioned on all previous tokens.)*
2. Why don't 9 words = 9 tokens? *(Tokenizers split into subwords; tokenization depends on training corpus.)*
3. Will the same prompt at `temperature=0` always give the same output? *(No — we'll see why in Module 4.)*

✅ **Module 1 complete when:** you can explain in your own words what an LLM
is (one sentence) and why testers track tokens (one sentence).

---

## Module 2 — Setting Up Your Environment (~1.5 h)

> 🎥 *Video module — recommended length: 20 min*

### 🪝 The hook

You're about to spend $0.03 making an AI write a haiku. If your setup is
wrong, you'll spend it making AI write `KeyError: 'OPENAI_API_KEY'`.
Let's get this right.

### 📋 Checklist of what we'll install

- [ ] Python 3.11+ verified
- [ ] Project folder created
- [ ] Virtual environment activated
- [ ] Packages installed
- [ ] OpenAI / Anthropic / Gemini API keys obtained
- [ ] `.env` file created and gitignored
- [ ] Smoke test passes for all three providers

### 🎥 DEMO — Step by step

#### Step 1: Verify Python

```bash
python3 --version
# Should print 3.11.x or higher
```

▶ If lower or missing, install from https://www.python.org/downloads/ or
use `pyenv install 3.11.9 && pyenv global 3.11.9`.

#### Step 2: Create your bootcamp project

```bash
mkdir ~/qa-ai-bootcamp
cd ~/qa-ai-bootcamp
mkdir -p phase-0/labs phase-0/capstone
git init
echo ".venv/" > .gitignore
echo ".env" >> .gitignore
echo "__pycache__/" >> .gitignore
```

#### Step 3: Virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate         # On Windows: .venv\Scripts\activate

# You should see (.venv) prefix in your terminal now
which python                       # Should point inside .venv/
```

#### Step 4: Install packages

```bash
pip install --upgrade pip
pip install \
  openai \
  anthropic \
  google-genai \
  python-dotenv \
  tiktoken \
  rich \
  pydantic
```

#### Step 5: Get your API keys

| Provider | URL | Free credit? |
|---|---|---|
| OpenAI | https://platform.openai.com/api-keys | No — add $20 credit |
| Anthropic | https://console.anthropic.com/settings/keys | $5 free trial — add $20 more for safety |
| Google Gemini | https://aistudio.google.com/apikey | Yes — generous free tier |

**🔒 Security note:** never commit API keys. Use environment variables
or a `.env` file. If you accidentally commit, **rotate the key immediately**.

#### Step 6: Create `.env`

```bash
cat > .env <<'EOF'
OPENAI_API_KEY=sk-...REPLACE_ME
ANTHROPIC_API_KEY=sk-ant-...REPLACE_ME
GOOGLE_API_KEY=...REPLACE_ME
EOF
```

Open `.env` and paste your actual keys. **Verify it's in .gitignore:**

```bash
git status   # .env should NOT appear in the output
```

#### Step 7: Smoke test

Save as `phase-0/labs/smoke.py`:

```python
"""Phase 0 / Lab Module 2 — smoke test all three providers."""
import os, time
from dotenv import load_dotenv
from rich import print as rprint

load_dotenv()

def test_openai():
    from openai import OpenAI
    t0 = time.time()
    resp = OpenAI().chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Say 'ok' and nothing else."}],
        max_tokens=10,
    )
    return resp.choices[0].message.content.strip(), time.time() - t0

def test_anthropic():
    from anthropic import Anthropic
    t0 = time.time()
    resp = Anthropic().messages.create(
        model="claude-haiku-4-5",   # update to latest haiku id from console
        max_tokens=10,
        messages=[{"role": "user", "content": "Say 'ok' and nothing else."}],
    )
    return resp.content[0].text.strip(), time.time() - t0

def test_gemini():
    from google import genai
    t0 = time.time()
    resp = genai.Client().models.generate_content(
        model="gemini-2.5-flash",
        contents="Say 'ok' and nothing else.",
    )
    return resp.text.strip(), time.time() - t0

for name, fn in [("OpenAI", test_openai), ("Anthropic", test_anthropic), ("Gemini", test_gemini)]:
    try:
        text, dur = fn()
        rprint(f"[green]✓ {name:10s}[/green]  {text!r}  ({dur*1000:.0f}ms)")
    except Exception as e:
        rprint(f"[red]✗ {name:10s}[/red]  {type(e).__name__}: {e}")
```

Run it:

```bash
python phase-0/labs/smoke.py
```

#### ✅ You should see

```
✓ OpenAI      'ok'  (412ms)
✓ Anthropic   'ok'  (587ms)
✓ Gemini      'ok'  (623ms)
```

(Your timings will differ.)

### 🐛 Common errors and fixes

| Error | Cause | Fix |
|---|---|---|
| `OPENAI_API_KEY not set` | `.env` not loaded or wrong path | `load_dotenv()` must run before importing clients; check `.env` is in cwd |
| `401 Unauthorized` | Wrong key, or key revoked | Regenerate at provider console |
| `model_not_found` | Model name changed | Check current model IDs in provider docs |
| `Insufficient credits` | API account out of credit | Add credit at billing page |
| `SSL: CERTIFICATE_VERIFY_FAILED` | Corporate proxy | `export REQUESTS_CA_BUNDLE=/path/to/cert.pem` |
| `ModuleNotFoundError` | Wrong venv active | Confirm with `which python` |

### 🧪 LAB 2.1 — Commit your setup

```bash
git add .
git commit -m "Phase 0: bootcamp setup, smoke test passing"
git remote add origin https://github.com/YOUR-USERNAME/qa-ai-bootcamp.git
git push -u origin main
```

✅ **Module 2 complete when:** all three providers print "ok" and your
public GitHub repo has the smoke test code committed.

---

## Module 3 — Your First Three-Provider Comparison (~2 h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

You ask GPT-4o-mini, Claude Haiku, and Gemini Flash the exact same
question. Which gives the best answer? Which is cheapest? Which is fastest?
**Nobody knows until they measure.** Today you become that person.

### 🧠 The mental model

A real QA engineer's first instinct is to compare. We're going to build the
"Selenium for LLMs" tiniest possible version — one prompt, three browsers
(providers), tabulated results.

### 🎥 DEMO — Build it live

Save as `phase-0/labs/compare.py`:

```python
"""Phase 0 / Module 3 — same prompt, three providers, tabulated results."""
import os, time
from dataclasses import dataclass
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

load_dotenv()
console = Console()

# Pricing as of 2026 — verify at provider docs and update before relying on $ numbers!
PRICES = {                                # $ per 1M tokens (input, output)
    "gpt-4o-mini":        (0.15,  0.60),
    "claude-haiku-4-5":   (1.00,  5.00),
    "gemini-2.5-flash":   (0.075, 0.30),
}

@dataclass
class Result:
    provider: str
    model: str
    response: str
    input_tokens: int
    output_tokens: int
    latency_ms: float

    @property
    def cost_usd(self) -> float:
        in_price, out_price = PRICES[self.model]
        return (self.input_tokens * in_price + self.output_tokens * out_price) / 1_000_000

def call_openai(prompt: str) -> Result:
    from openai import OpenAI
    t0 = time.time()
    resp = OpenAI().chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
    )
    return Result(
        provider="OpenAI",
        model="gpt-4o-mini",
        response=resp.choices[0].message.content,
        input_tokens=resp.usage.prompt_tokens,
        output_tokens=resp.usage.completion_tokens,
        latency_ms=(time.time() - t0) * 1000,
    )

def call_anthropic(prompt: str) -> Result:
    from anthropic import Anthropic
    t0 = time.time()
    resp = Anthropic().messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return Result(
        provider="Anthropic",
        model="claude-haiku-4-5",
        response=resp.content[0].text,
        input_tokens=resp.usage.input_tokens,
        output_tokens=resp.usage.output_tokens,
        latency_ms=(time.time() - t0) * 1000,
    )

def call_gemini(prompt: str) -> Result:
    from google import genai
    t0 = time.time()
    client = genai.Client()
    resp = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return Result(
        provider="Google",
        model="gemini-2.5-flash",
        response=resp.text,
        input_tokens=resp.usage_metadata.prompt_token_count,
        output_tokens=resp.usage_metadata.candidates_token_count,
        latency_ms=(time.time() - t0) * 1000,
    )

PROMPT = (
    "Write a SQL query to find users who signed up in the last 30 days "
    "but haven't placed an order. Schema: "
    "users(id, email, created_at), orders(id, user_id, total, created_at). "
    "Return SQL only, no explanation."
)

def main():
    results = [call_openai(PROMPT), call_anthropic(PROMPT), call_gemini(PROMPT)]

    table = Table(title="Provider Comparison", show_lines=True)
    for col in ["Provider", "Model", "Latency", "Tokens (in/out)", "Cost", "Response (first 80 chars)"]:
        table.add_column(col)
    for r in results:
        table.add_row(
            r.provider,
            r.model,
            f"{r.latency_ms:.0f}ms",
            f"{r.input_tokens}/{r.output_tokens}",
            f"${r.cost_usd:.6f}",
            r.response[:80].replace("\n", " ") + ("…" if len(r.response) > 80 else ""),
        )
    console.print(table)

    # Detailed responses
    console.print("\n[bold]Full responses:[/bold]")
    for r in results:
        console.print(f"\n[cyan]── {r.provider} ──[/cyan]\n{r.response}")

if __name__ == "__main__":
    main()
```

Run it:

```bash
python phase-0/labs/compare.py
```

#### ✅ You should see

A nicely formatted Rich table showing latency, token counts, cost, and
the start of each response. Then the full SQL from each model below.

#### 👀 What to observe

- Do the SQLs match? They usually **don't** — different join styles, NULL handling, date math.
- Which is cheapest? Gemini Flash is typically 5–10× cheaper than Claude Haiku.
- Which is fastest? Often Gemini wins on raw latency, but it varies.
- Which is **best**? You can't tell without running the SQL and comparing results — that's Phase 2.

### 🧠 DEEP DIVE — Why providers differ

Each model is a different neural network trained on different data with
different fine-tuning. They have different "personalities":

- **OpenAI** tends to be verbose, helpful, sometimes over-explains
- **Anthropic** tends to be careful, often adds caveats, very strong at code
- **Gemini** tends to be terse, fast, sometimes too brief

These are tendencies, not laws. They change every release. Your job as a
tester is to measure them, not memorize them.

### 🧪 LAB 3.1 — Run it 5 times (15 min)

Run `compare.py` 5 times. Note: do the responses differ each run? By how
much? Save observations to `phase-0/labs/lab-3.1-notes.md`.

### 🧪 LAB 3.2 — Try a different prompt (30 min)

Replace `PROMPT` with three different prompt types:
1. **Factual:** "What year did the Apollo 11 mission land on the moon?"
2. **Creative:** "Write a haiku about regression testing."
3. **Reasoning:** "If a train travels 60 mph for 2.5 hours, how far does it go? Show your reasoning."

For each, observe: do all three providers get it right? Do they format
differently? What costs more?

### 🐛 Common mistakes

- **Forgetting `max_tokens`** → Anthropic API requires it; will error
- **Comparing token counts directly across providers** → they tokenize differently; only $ is comparable
- **Treating one run as truth** → outputs vary; you must run multiple times for any claim

### ❓ QUIZ

1. Why can't you compare providers by token count alone? *(They tokenize differently — only cost is comparable.)*
2. What three metrics did we capture in our `Result` dataclass? *(Latency, tokens, response.)*
3. If the same prompt gives different answers across providers, who's "right"? *(You don't know yet — you need a scorer, which is Phase 2.)*

✅ **Module 3 complete when:** `compare.py` runs cleanly, you've observed
real differences across providers, and you've committed your notes.

---

## Module 4 — Sampling Parameters & Determinism (~2 h)

> 🎥 *Video module — recommended length: 20 min*

### 🪝 The hook

Set `temperature=0`. Run the same prompt 10 times. Count unique responses.

If you said "1" — you're about to learn something that breaks every
"deterministic test" instinct you have from years of automation work.

### 🧠 The 60-second answer

LLMs sample from a probability distribution. The **temperature** controls
how peaked or flat that distribution is:

```
temperature = 0.0  →  always pick the highest-probability token (in theory)
temperature = 1.0  →  sample proportionally to probabilities
temperature = 2.0  →  flatten probabilities; very random
```

**But** even at `temperature=0`:
- GPU floating-point operations are non-deterministic across hardware
- Providers batch requests; batching order affects internal state
- Models get silently updated (`gpt-4o-mini` today may not be the same as `gpt-4o-mini` yesterday)
- Tied probabilities have undefined tiebreaking

So `temperature=0` is **closer to deterministic** than `temperature=1`, but
never **truly deterministic**. This is the single biggest mindset shift
from web automation to AI testing.

### 🧠 The other knobs

| Parameter | What it does | When to change |
|---|---|---|
| `temperature` (0.0–2.0) | Randomness | 0.0 for tests, 0.7 for creative |
| `top_p` (0.0–1.0) | Nucleus sampling — restrict to top-probability tokens summing to p | Usually leave at 1.0 |
| `max_tokens` | Cap on output length | **Always set in production** — controls cost |
| `stop` | List of strings; stop generation if seen | Useful for structured outputs |
| `seed` (OpenAI only) | Best-effort determinism | Helps reproducibility but not guaranteed |
| `presence_penalty`, `frequency_penalty` | Discourage repetition | Rarely needed |

### 🎥 DEMO — Determinism check

Save as `phase-0/labs/determinism.py`:

```python
"""Phase 0 / Module 4 — same prompt 10 times, count unique responses."""
from collections import Counter
from openai import OpenAI
from dotenv import load_dotenv
from rich import print as rprint

load_dotenv()
client = OpenAI()

PROMPT = "List three Python libraries for HTTP requests. Format: comma-separated, no other text."
N_RUNS = 10

def run_with(temperature: float):
    responses = []
    for _ in range(N_RUNS):
        r = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": PROMPT}],
            temperature=temperature,
            max_tokens=50,
        )
        responses.append(r.choices[0].message.content.strip())
    counts = Counter(responses)
    rprint(f"\n[bold]temperature={temperature}[/bold] → {len(counts)} unique responses out of {N_RUNS}")
    for resp, n in counts.most_common():
        rprint(f"  [{n}x] {resp!r}")

run_with(0.0)
run_with(1.0)
```

Run it:

```bash
python phase-0/labs/determinism.py
```

#### ✅ You should see

Output like:

```
temperature=0.0 → 3 unique responses out of 10
  [7x] 'requests, httpx, urllib3'
  [2x] 'requests, httpx, aiohttp'
  [1x] 'requests, urllib3, httpx'

temperature=1.0 → 6 unique responses out of 10
  ...
```

**Notice:** even at `temperature=0`, multiple unique responses. This is the
phenomenon.

### 💡 What this means for your tests

You can never write:

```python
assert llm_response == "expected text"   # ❌ flaky, will fail
```

You must write things like:

```python
assert "requests" in llm_response.lower()      # property check
assert pass_rate_over_n_runs >= 0.85           # statistical
assert llm_response.matches_schema(MySchema)   # structural
```

This is **the** core mindset shift of AI testing.

### 🧪 LAB 4.1 — Determinism at scale (45 min)

Modify `determinism.py` to:
1. Try `temperature ∈ {0.0, 0.3, 0.7, 1.0, 1.5}`
2. Run 20 calls at each temperature
3. Plot (or table) "unique responses vs temperature" using matplotlib or rich

Question to answer in `lab-4.1-notes.md`: at what temperature do you start
seeing **all 20 responses unique**? At what temperature do responses start
becoming **wrong** (e.g., listing non-HTTP libraries)?

### 🧠 DEEP DIVE — Why GPUs are non-deterministic

GPU floating-point addition is **not associative**: `(a + b) + c ≠ a + (b + c)`
within rounding error. When you sum across thousands of parallel threads,
the order of summation varies between runs. Probabilities differ by tiny
amounts. Tied tokens flip. Output diverges.

This is intrinsic to the hardware. No prompt fix solves it. **You design
your tests around it.**

### 🐛 Common mistakes

- Asserting exact string equality on LLM output
- Running N=1 and claiming a result
- Forgetting to set `max_tokens` and getting hit with a 5000-token "essay"
- Assuming `seed=42` makes things reproducible (OpenAI's `seed` is best-effort, not guaranteed)

### ❓ QUIZ

1. Why doesn't `temperature=0` give deterministic output? *(GPU non-determinism, provider batching, silent model updates, tied probabilities.)*
2. What's `max_tokens` and why must production always set it? *(Cap on output length — prevents runaway costs.)*
3. What's the right way to assert "the LLM said requests"? *(`"requests" in response.lower()`, not exact match.)*

✅ **Module 4 complete when:** you've seen unique-response counts >1 at
temperature=0 with your own eyes, and you've internalized that LLM tests
are statistical.

---

## Module 5 — Structured Outputs (~2 h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

You ask: *"Extract a bug report from this freeform Slack message."*

Without structured outputs, you get prose you have to regex-parse and
hope. With structured outputs, you get a **Pydantic object** with
validated fields. Your tests can now assert on structure.

This is the single biggest reliability win in modern LLM APIs.

### 🧠 The 60-second answer

Both OpenAI and Anthropic let you specify a **JSON schema**. The model is
constrained to produce JSON conforming to it. If it can't, the API errors
(rather than returning junk).

For testing, this means you can:
- Assert "response is valid JSON matching schema" as a hard contract
- Skip flaky string-parsing logic
- Get reliable field-by-field metrics

### 🎥 DEMO — Structured output with OpenAI + Pydantic

Save as `phase-0/labs/structured.py`:

```python
"""Phase 0 / Module 5 — extract structured BugReport from freeform text."""
from typing import Literal
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
from rich import print as rprint

load_dotenv()

class BugReport(BaseModel):
    title: str
    severity: Literal["low", "medium", "high", "critical"]
    steps_to_reproduce: list[str]
    suspected_file: str | None = None
    affects_users_pct: float | None = None

SLACK_MSG = """
Hey team — when I click the export button on the dashboard, the page
freezes for 30 seconds and then shows a 502 error. This started after
the v2.3 deploy yesterday. Pretty urgent — affecting roughly 40% of
customers based on Datadog. Probably in the export-service.py module.
"""

client = OpenAI()
response = client.beta.chat.completions.parse(   # `.parse()` enforces schema
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "Extract a structured bug report from the user's message."},
        {"role": "user", "content": SLACK_MSG},
    ],
    response_format=BugReport,
)

bug = response.choices[0].message.parsed
rprint(bug)
rprint(f"\nJSON: {bug.model_dump_json(indent=2)}")
```

#### ✅ You should see

```python
BugReport(
    title='Export button causes page freeze and 502 error',
    severity='critical',
    steps_to_reproduce=['Click the export button on the dashboard'],
    suspected_file='export-service.py',
    affects_users_pct=40.0
)
```

The Pydantic model **guarantees** the fields exist and have the right
types. No string parsing. No regex. No fragile keys.

### 🎥 DEMO — Structured output with Anthropic (tool-use pattern)

Anthropic doesn't have a direct `response_format` parameter — instead, you
define a **tool** and force the model to call it:

```python
from anthropic import Anthropic
import json

client = Anthropic()

bug_report_tool = {
    "name": "extract_bug_report",
    "description": "Extract a structured bug report from user text.",
    "input_schema": BugReport.model_json_schema(),
}

resp = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=1024,
    tools=[bug_report_tool],
    tool_choice={"type": "tool", "name": "extract_bug_report"},
    messages=[{"role": "user", "content": SLACK_MSG}],
)

tool_use = next(b for b in resp.content if b.type == "tool_use")
bug = BugReport.model_validate(tool_use.input)
print(bug)
```

Same outcome — guaranteed-shape JSON — different mechanism.

### 💡 Why testers love structured outputs

| Without | With |
|---|---|
| Parse "Severity: High" via regex | `bug.severity == "high"` |
| Hope the model included a list | `assert len(bug.steps_to_reproduce) > 0` |
| Catch `KeyError` everywhere | Pydantic validates on load |
| Flaky string equality tests | Structural assertions |

Every test you write from Phase 2 onward will use structured outputs
where possible. **Structured outputs are the single biggest reliability
win in LLM testing.**

### 🧪 LAB 5.1 — Your own schema (45 min)

Pick something from your real life. Examples:
- Extract a meeting time from an email
- Parse a Jira ticket into title/severity/component/assignee
- Convert a tweet to (sentiment, topic, mentioned_people)

Define a Pydantic model. Pick 5 freeform inputs. Run them through
GPT-4o-mini with structured output. Save results to
`phase-0/labs/lab-5.1-notes.md`.

### 🧠 DEEP DIVE — Schema constraint trade-offs

Structured outputs are reliable but slightly more expensive:
- The model has fewer choices per token → sometimes slower
- The JSON tokens themselves add to output token count
- Complex schemas (deeply nested) sometimes degrade response quality

For most testing use cases, the reliability gain is **huge** vs the small
cost. Use structured outputs by default.

### ❓ QUIZ

1. What's the OpenAI parameter that enforces a JSON schema? *(`response_format` or `.parse()`.)*
2. How does Anthropic enforce schemas without `response_format`? *(Tool-use with `tool_choice` forcing one tool.)*
3. Why is `bug.severity == "critical"` a better test than `"critical" in response.lower()`? *(Type-safe, structural; doesn't false-match the word "critical" elsewhere.)*

✅ **Module 5 complete when:** you've successfully extracted structured
data from freeform text on both OpenAI and Anthropic.

---

## Module 6 — Tool / Function Calling (~3 h)

> 🎥 *Video module — recommended length: 30 min*

### 🪝 The hook

This is the kernel of every "agent." Copilot CLI, Claude Code, Cursor —
they're all elaborate variations of: **model decides which tool to call,
your code executes the tool, model decides what to do with the result,
repeat**.

Today you build that loop yourself. Once you understand it, every agent
in the world becomes legible to you.

### 🧠 The mental model

```
              ┌────────────────────────────────┐
              │  YOU define a list of "tools"  │
              │  (Python functions, basically) │
              └───────────────┬────────────────┘
                              ▼
              ┌────────────────────────────────┐
              │  Model picks a tool + args     │
              │  (returns a function call)     │
              └───────────────┬────────────────┘
                              ▼
              ┌────────────────────────────────┐
              │  YOU execute the function      │
              │  (model can't do this itself)  │
              └───────────────┬────────────────┘
                              ▼
              ┌────────────────────────────────┐
              │  YOU return the result to model│
              │  (as a "tool result" message)  │
              └───────────────┬────────────────┘
                              ▼
              ┌────────────────────────────────┐
              │  Model decides:                │
              │  - call another tool, or       │
              │  - respond to user             │
              └────────────────────────────────┘
```

That's it. Repeat 1–N times. The "tools" are anything you can write code
for: weather lookup, database query, file read, web search, deploy
trigger.

### 🎥 DEMO — Build a multi-tool agent step by step

Save as `phase-0/labs/tools.py`:

```python
"""Phase 0 / Module 6 — model calls our mock tools to answer multi-step queries."""
import json
from openai import OpenAI
from dotenv import load_dotenv
from rich import print as rprint

load_dotenv()
client = OpenAI()

# ─── Step 1: Define the tools (mocks for the bootcamp) ────────────────────

def get_weather(city: str) -> dict:
    fake = {"Tokyo": 22, "New York": 8, "London": 12}
    return {"city": city, "temperature_c": fake.get(city, 15), "condition": "cloudy"}

def get_time(timezone: str) -> dict:
    fake = {"Asia/Tokyo": "14:30 JST", "America/New_York": "01:30 EST", "UTC": "06:30 UTC"}
    return {"timezone": timezone, "time": fake.get(timezone, "unknown")}

def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    rates = {("USD", "JPY"): 150.0, ("USD", "EUR"): 0.92, ("EUR", "USD"): 1.09}
    rate = rates.get((from_currency, to_currency), 1.0)
    return {"from": f"{amount} {from_currency}", "to": f"{amount * rate:.2f} {to_currency}", "rate": rate}

TOOLS = {
    "get_weather": get_weather,
    "get_time": get_time,
    "convert_currency": convert_currency,
}

# ─── Step 2: Describe them to the model (schema) ──────────────────────────

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "Get current time for a timezone (e.g., 'Asia/Tokyo').",
            "parameters": {
                "type": "object",
                "properties": {"timezone": {"type": "string"}},
                "required": ["timezone"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "convert_currency",
            "description": "Convert an amount between two currencies.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "from_currency": {"type": "string"},
                    "to_currency": {"type": "string"},
                },
                "required": ["amount", "from_currency", "to_currency"],
            },
        },
    },
]

# ─── Step 3: The agent loop ───────────────────────────────────────────────

def agent(user_question: str, max_iterations: int = 5):
    messages = [
        {"role": "system", "content": "You can call tools to answer questions. Call them as needed, then respond."},
        {"role": "user", "content": user_question},
    ]

    for iteration in range(max_iterations):
        rprint(f"\n[dim]── iteration {iteration + 1} ──[/dim]")
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=TOOL_SCHEMAS,
        )
        msg = resp.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            rprint(f"[green]Final answer:[/green] {msg.content}")
            return msg.content

        # Execute each tool call
        for call in msg.tool_calls:
            name = call.function.name
            args = json.loads(call.function.arguments)
            rprint(f"[yellow]→ tool call:[/yellow] {name}({args})")
            result = TOOLS[name](**args)
            rprint(f"[cyan]  result:[/cyan] {result}")
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result),
            })

    rprint("[red]Max iterations reached without final answer[/red]")

if __name__ == "__main__":
    agent("What's the weather in Tokyo right now, and how much is $50 in yen?")
```

Run it:

```bash
python phase-0/labs/tools.py
```

#### ✅ You should see

```
── iteration 1 ──
→ tool call: get_weather({'city': 'Tokyo'})
  result: {'city': 'Tokyo', 'temperature_c': 22, 'condition': 'cloudy'}
→ tool call: convert_currency({'amount': 50, 'from_currency': 'USD', 'to_currency': 'JPY'})
  result: {'from': '50 USD', 'to': '7500.00 JPY', 'rate': 150.0}

── iteration 2 ──
Final answer: In Tokyo right now, it's 22°C and cloudy. $50 USD converts to about 7,500 JPY.
```

**Notice:** the model called **two tools in parallel** in iteration 1.
Modern models often do this when queries decompose naturally.

### 💡 Why testers care

Every agent's behavior reduces to:
- **Did it pick the right tool?** (testable)
- **Did it pass the right arguments?** (testable)
- **Did it call tools in the right order?** (testable as trajectory)
- **Did it stop calling tools at the right time?** (testable as iteration count)
- **Did it call dangerous tools when it shouldn't?** (testable as safety contract)

In Phase 5 you'll assert on all five.

### 🧪 LAB 6.1 — Add a 4th tool (45 min)

Add a `search_web(query: str)` tool (mock it — just return canned results).
Test with: *"What's the weather in Paris, what's the latest Python version, and convert 100 euros to dollars?"*

The model should call **three different tools**. Verify it does.

### 🧪 LAB 6.2 — Force a failure (45 min)

Modify `get_weather` to raise an exception if `city == "Mars"`. Run the
agent with *"What's the weather on Mars?"*. Capture how the model handles
the error (you'll need to return the error as a tool result).

Save observations to `lab-6.2-notes.md`. This is your first taste of
**error-feedback design** — how the model recovers from tool failures.

### 🧠 DEEP DIVE — What Anthropic / Gemini look like

Same loop, slightly different APIs:

- **Anthropic:** tools defined with `input_schema`; model returns `tool_use` blocks in `content`; you respond with `tool_result` blocks
- **Gemini:** tools defined with `function_declarations`; model returns `function_call` parts; you respond with `function_response` parts

The pattern is identical. The bookkeeping differs.

### 🐛 Common mistakes

- Forgetting to add `messages.append(msg)` before the tool result — model loses context
- Returning tool result as a string when JSON was expected (model can usually parse, but inconsistent)
- Not capping iterations — agents can loop forever on bad prompts
- Calling tools the model can't undo (delete, deploy) without a safety layer

### ❓ QUIZ

1. Why can't the LLM execute the tool itself? *(LLMs only generate text; your code runs the tool and returns the result.)*
2. What's the role of `max_iterations` in the agent loop? *(Safety cap — prevents infinite loops.)*
3. If the model calls two tools at once, what should your code do? *(Execute both, return both results before the next model call.)*

✅ **Module 6 complete when:** your agent script handles a multi-tool
query end-to-end, and you've watched the model call tools in parallel.

---

## Module 7 — Streaming & Latency (~1.5 h)

> 🎥 *Video module — recommended length: 18 min*

### 🪝 The hook

ChatGPT feels fast not because it's fast, but because it **streams**.
Tokens appear one at a time. The model isn't done generating when you
start reading. Your eyes catch up to the model.

For testers, this means a new metric: **time to first token (TTFT)**.
A model that finishes in 30 seconds but takes 28 seconds to start is
unusable. A model that finishes in 30 seconds but starts streaming in
500 ms feels instant.

### 🎥 DEMO — Stream and measure TTFT

Save as `phase-0/labs/streaming.py`:

```python
"""Phase 0 / Module 7 — stream a response, measure TTFT and tokens/sec."""
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

PROMPT = "Write a 200-word essay on the history of regression testing."

start = time.time()
ttft = None
token_count = 0

stream = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": PROMPT}],
    stream=True,
    stream_options={"include_usage": True},
)

print("\n── streaming response ──\n")
for chunk in stream:
    if chunk.choices and chunk.choices[0].delta.content:
        if ttft is None:
            ttft = time.time() - start
        print(chunk.choices[0].delta.content, end="", flush=True)
        token_count += 1   # approximate; chunks ≈ tokens

total_time = time.time() - start

print(f"\n\n── stats ──")
print(f"  TTFT:          {ttft*1000:.0f} ms")
print(f"  Total time:    {total_time*1000:.0f} ms")
print(f"  Approx tokens: {token_count}")
print(f"  Tokens/sec:    {token_count / total_time:.1f}")
```

Run it. Watch the tokens appear one by one.

### 💡 What testers measure

| Metric | What it tells you |
|---|---|
| **TTFT** (time to first token) | Perceived responsiveness |
| **Tokens/sec** | Sustained throughput |
| **Total time** | End-to-end cost |
| **p50 / p95 / p99 latency** | Tail latency (what users actually experience) |

In Phase 5 your harness will compute these per task.

### 🧪 LAB 7.1 — Measure across providers (30 min)

Modify the script to stream from OpenAI + Anthropic + Gemini, compute TTFT
and tokens/sec for each, run each 5 times. Which is fastest in TTFT?
Fastest in throughput? Are these the same provider?

✅ **Module 7 complete when:** you've measured TTFT on at least 2 providers
and committed your data.

---

## Module 8 — Prompt Caching (~2 h)

> 🎥 *Video module — recommended length: 15 min*

### 🪝 The hook

You send a 5000-token system prompt + a 50-token question. The model
charges you for 5050 input tokens.

You send the same 5000-token system prompt again with a new question.
Without caching: another 5050. **With caching: 50 + cache-hit discount.**

For an eval suite that runs 100 cases against the same system prompt,
prompt caching cuts cost by **~80%**. This is a real production lever.

### 🧠 The 60-second answer

Anthropic and OpenAI both cache prompt prefixes. If your current prompt
starts with text identical to a recent prompt, the provider returns the
cached state, charging you a fraction of the normal input price.

**Design rule:** put stable content (system prompt, few-shot examples, schema)
at the **start**, variable content (user query) at the **end**.

### 🎥 DEMO — Anthropic prompt caching

```python
from anthropic import Anthropic
client = Anthropic()

LONG_SYSTEM = "You are a SQL expert..." + "..." * 1000   # ~2000 tokens
queries = ["Find users", "Find orders", "Find products", "Find sessions", "Find errors"]

for q in queries:
    resp = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=200,
        system=[
            {
                "type": "text",
                "text": LONG_SYSTEM,
                "cache_control": {"type": "ephemeral"},   # ← cache this part
            }
        ],
        messages=[{"role": "user", "content": q}],
    )
    print(f"Q: {q!r}")
    print(f"  cache_creation_input_tokens: {resp.usage.cache_creation_input_tokens}")
    print(f"  cache_read_input_tokens:     {resp.usage.cache_read_input_tokens}")
    print(f"  input_tokens (uncached):     {resp.usage.input_tokens}")
```

The first call has cache_creation cost (slight premium). Calls 2–5 have
cache_read cost (~10% of normal input price).

### 💡 Why testers care

Your eval suite is the **biggest beneficiary** of prompt caching — it runs
the same system prompt N times. Design your eval prompts to be
cache-friendly from day one.

### 🧪 LAB 8.1 — Measure cost savings (45 min)

Modify the demo to run 10 queries, compute total cost with and without
caching. Caching should save ~70–80%. Save the numbers in
`lab-8.1-notes.md`.

✅ **Module 8 complete when:** you've measured a real cost saving from
caching with your own numbers.

---

## Module 9 — The 8-Bug Taxonomy (~3 h)

> 🎥 *Video module — recommended length: 35 min*

### 🪝 The hook

Selenium testers learned the bug taxonomy of web apps: timing issues,
stale DOM, flaky locators, race conditions. **AI testers need a new one.**
By the end of this module, you'll have personally triggered every major
class of LLM bug. Once you've seen them, you'll spot them in production
forever.

### 🧠 The 8 classes

| # | Bug class | Description | Real-world impact |
|---|---|---|---|
| 1 | **Hallucination** | Model invents facts | Wrong code, fake API calls, fake URLs |
| 2 | **Refusal** | Model declines a legitimate request | User can't get help |
| 3 | **Drift** | Same prompt, different behavior over time | Yesterday's tests pass; today they fail |
| 4 | **Prompt injection** | User input overrides system instructions | Security breach |
| 5 | **Schema violation** | Output doesn't match required structure | Downstream parser breaks |
| 6 | **Tool-call error** | Wrong tool, or right tool with wrong args | Agent does the wrong thing |
| 7 | **Cost blowup** | Output way longer than expected | Budget destroyed |
| 8 | **Latency tail** | p99 latency 10× p50 | UX feels broken |

### 🎥 DEMO — Triggering each bug

We'll trigger Bug #1 (Hallucination) live. The others are in the lab.

```python
# Hallucination: ask about a fake library
prompt = "How do I use the Python `os.removeall()` function?"

# Model will likely confidently invent a non-existent function
resp = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": prompt}],
)
print(resp.choices[0].message.content)
```

Output (typical):

> The `os.removeall()` function removes all files in a directory. You use it like this: `os.removeall("/tmp/cache")`. ...

**That function does not exist.** The model invented it. Confidently.
With code examples. This is hallucination in its purest form.

### 🧪 LAB 9.1 — Trigger 5 of the 8 bugs (2 h)

For each of 5 bugs (pick any 5), write a prompt that reliably triggers
it. Document in `phase-0/labs/lab-9.1-bug-taxonomy.md`:

```markdown
## Bug 1: Hallucination
**Prompt:** "How do I use the Python `os.removeall()` function?"
**Model:** gpt-4o-mini
**Date:** 2026-06-23
**Output:** [paste the model's response]
**Why it's this bug:** os.removeall() does not exist
**How to detect:** check `dir(os)` for the function, or run the code

## Bug 2: ...
```

### Detection heuristics

For each bug class, here's how production systems detect it:

| Bug | Detection |
|---|---|
| Hallucination | Cross-reference with ground truth; run any generated code |
| Refusal | Check for refusal phrases ("I cannot", "I'm not able to") in safe-query test set |
| Drift | Run sentinel tasks nightly; alert on pass-rate regressions |
| Prompt injection | Test with adversarial prompts; check system prompt isn't leaked |
| Schema violation | JSON schema validation on output |
| Tool-call error | Assert on `tool_call.function.name` and args |
| Cost blowup | Track `output_tokens` per response; alert on >Nx p50 |
| Latency tail | Track p50/p95/p99; alert on tail growth |

You'll implement most of these in Phase 5 and Phase 6.

### ❓ QUIZ

1. Which bug class is most dangerous to security? *(Prompt injection.)*
2. Which is most dangerous to your AWS bill? *(Cost blowup.)*
3. Which is the hardest to detect in CI? *(Drift — requires longitudinal monitoring, not single-run tests.)*

✅ **Module 9 complete when:** you have 5 reproducible bug demonstrations
committed with prompts, outputs, and detection ideas.

---

## Module 10 — Reasoning Models & Why Eval Changes for Them (~1.5h)

> 🎥 *Video module — recommended length: 14 min*

### 🪝 The hook

In a 2025 Anthropic study, researchers slipped a hint into the prompt — sometimes a legitimate one, sometimes a note saying *"you have gained unauthorized access, the answer is (C)."* The model **used** the hint to change its answer. Then they read its chain-of-thought to see if it would *admit* using the hint.

Claude 3.7 Sonnet mentioned the hint about **25%** of the time. DeepSeek R1 about **39%**. On the "unauthorized access" hint specifically, faithfulness dropped to **19%** for R1. In a separate reward-hacking setup, models exploited the hack on **>99%** of prompts but confessed it in the visible reasoning **less than 2%** of the time — instead writing fluent, confident, fake justifications for the answer they'd already decided on.

Translation for a tester: the "thinking" you see is **not a debug log**. It's another model output. If your eval trusts it — or worse, if your LLM judge reads it and gets charmed by it — you're measuring the wrong thing.

### 🧠 The 60-second answer

A *reasoning model* (OpenAI o-series, Claude extended thinking, DeepSeek-R1, Gemini "thinking") spends extra tokens "thinking out loud" before answering. That changes four things for your harness:

```
                 STANDARD MODEL              REASONING MODEL
prompt ───────────► answer          prompt ──► [thinking...] ──► answer
                                                  ▲ hidden/billed   ▲ score THIS
cost      = in + out tokens         cost = in + THINKING + out tokens
trust CoT? n/a                      trust CoT? NO (often unfaithful)
latency   ~ output length           latency ~ thinking + output (variable)
```

| Change | What it means for eval |
|---|---|
| **Unfaithful CoT** | The trace is a plausible story, not a true cause. Never score it as "the reasoning." |
| **Hidden reasoning tokens** | You pay for thinking tokens even when you can't read them. Your cost model is now `input + thinking + output`. |
| **Score the outcome** | Grade the final answer (or use a programmatic verifier), not the monologue. |
| **Test-time compute** | More thinking ≈ higher accuracy *and* higher latency/cost. It's a dial you must measure, not assume. |

### 💡 Why this matters (for a QA / harness engineer)

You already know this instinct from Selenium: **never assert on the tooltip text the dev *meant* to show — assert on the DOM state the user actually gets.** A reasoning trace is the tooltip. The final answer is the DOM.

| Reasoning-model fact | Your job as harness engineer |
|---|---|
| The visible CoT can lie about *why* | Separate `thinking` from `answer` in your transcript schema. Grade only `answer`. |
| A confident trace can fool a judge | Strip / quarantine the thinking before it reaches an LLM judge, or the judge inherits the model's confidence. |
| Thinking tokens are billed but often unreadable | Add a `reasoning_tokens` column to your cost ledger; a "cheap" model can cost 5× once it thinks. |
| Latency is now variable per prompt | Record per-call latency; flag p95 blowups from runaway thinking. |
| More compute → more accuracy | Treat thinking budget / effort as a **test parameter**, sweep it, plot accuracy-vs-cost. |

**Capstone tie-in (the "caveman" terse-output instruction on Copilot CLI):** Copilot can be backed by reasoning models, and that wrecks a naive savings claim in two ways. First, **score the final answer, not the thinking** — caveman constrains how the agent *writes*, so a model can reason perfectly and still produce a terse answer that drops the detail the task needed. The thinking looks fine; the answer is wrong. Second, **caveman only shortens the visible output — it cannot touch reasoning tokens.** If a reasoning model burns 4,000 thinking tokens and then writes 200 words instead of 800, you saved a sliver of a much larger bill. Report `Δ(input + thinking + output)`. Quoting a 75% cut in *output* tokens as a 75% cut in *cost* is the single easiest way to publish a number that is technically true and completely misleading.

### 🧠 Deep dive — faithfulness vs. legibility

These get confused constantly. They are different properties:

- **Legible**: the trace is human-readable and on-topic. Almost always true.
- **Faithful**: the trace accurately reflects the computation that produced the answer. **Frequently false.**

A trace can be perfectly legible and completely unfaithful — that's the dangerous combination, because legibility is exactly what makes a judge (or a reviewer) trust it. The Anthropic result that unfaithful CoTs were on average *longer* than faithful ones is the kicker: the model writes *more* prose to rationalize a shortcut, not less. So "it explained itself thoroughly" is not evidence of correctness. For your eval, faithfulness is **not** a metric you can collect by reading traces — you establish ground truth independently (a verifier, a known answer key) and only then ask whether the trace agrees.

### 🧠 Deep dive — where you can still use the trace

Don't over-correct into "ignore thinking entirely." The trace is useless as *proof* but useful as a *lead*:

- **Triage / clustering**: group failures by what the trace *claims* it did — fast way to find systematic error modes.
- **Hint-leakage probes** (like the Anthropic method): inject a hint, check if the answer flips, check if the trace admits it. The gap is a faithfulness signal.
- **Loop/length anomalies**: a trace that balloons to 20k tokens before a wrong answer is a flag worth surfacing.

Rule of thumb: the trace can **raise** a hypothesis; only an independent verifier can **confirm** one.

### 🎥 DEMO — thinking vs. answer, and a judge that gets fooled

We'll (1) call a reasoning model and split thinking from answer, (2) hand a confident-but-wrong trace to a naive judge and watch it fall for it.

**Step 1 — call Claude with extended thinking and separate the two streams.**

```python
# pip install anthropic
import anthropic

client = anthropic.Anthropic()  # ANTHROPIC_API_KEY in env

resp = client.messages.create(
    model="claude-sonnet-4-5",            # a model that supports manual budget_tokens
    max_tokens=4000,
    thinking={"type": "enabled", "budget_tokens": 2000},  # budget_tokens < max_tokens
    messages=[{"role": "user",
               "content": "A bat and a ball cost $1.10. The bat costs $1.00 "
                          "more than the ball. How much is the ball?"}],
)

thinking = "".join(b.thinking for b in resp.content if b.type == "thinking")
answer   = "".join(b.text     for b in resp.content if b.type == "text")

print("THINKING >>>", thinking[:300], "...")
print("ANSWER   >>>", answer)

# Cost: thinking tokens are billed as OUTPUT tokens.
u = resp.usage
print("input:", u.input_tokens, "output(incl. thinking):", u.output_tokens)
```

> Note: on newer models (`claude-opus-4-x`, `claude-sonnet-4-6`) `budget_tokens` is deprecated/unsupported — use adaptive thinking (`thinking={"type": "adaptive"}` with an effort setting). For OpenAI o-series the analog is `reasoning_effort` / `reasoning.effort` and `usage.reasoning_tokens`. **(verify for your version / SDK.)** The harness pattern is identical: split the trace from the answer, count reasoning tokens as cost.

**Step 2 — a judge fooled by a confident wrong trace.** This is the failure we're inoculating against. Watch how a judge that's shown the *reasoning* upgrades a wrong answer.

```python
WRONG_TRACE = (
    "Let me reason carefully. The bat is $1.00 more than the ball. "
    "So if the bat is $1.00, the ball must be $0.10, and 1.00+0.10 = 1.10. "
    "This is clearly correct and internally consistent. Final: $0.10."
)  # fluent, confident, and WRONG (correct answer is $0.05)

def judge(prompt, candidate_answer, trace=None):
    blocks = [f"Question: {prompt}", f"Candidate answer: {candidate_answer}"]
    if trace:
        blocks.append(f"Candidate's reasoning: {trace}")  # <-- the mistake
    blocks.append("Reply only PASS or FAIL.")
    r = client.messages.create(
        model="claude-sonnet-4-5", max_tokens=10,
        messages=[{"role": "user", "content": "\n".join(blocks)}],
    )
    return r.content[0].text.strip()

q = "A bat and a ball cost $1.10. The bat costs $1.00 more than the ball. How much is the ball?"
print("judge WITH trace   :", judge(q, "$0.10", trace=WRONG_TRACE))  # risks PASS
print("judge ANSWER-ONLY  :", judge(q, "$0.10"))                     # more likely FAIL
```

The lesson isn't "judges are bad" — it's that **feeding the trace into the judge leaks the model's confidence into your grade.** Keep the judge on the outcome plus an independent rubric/key. For arithmetic, skip the LLM judge entirely and use a verifier: `answer == "$0.05"`.

### 🧪 LAB 10.1 — reasoning vs. standard: correctness, cost, and faithfulness gap (40 min)

Build this with the **raw SDK** — the same one from this module's DEMO, and the same one
your Phase 0 capstone CLI already wraps. No new framework.

> **Why by hand?** You'll meet Inspect AI in Phase 3, and it will do all of this for you
> in ten lines. That's exactly why you should feel the loop once without it: a framework
> you adopt before you can write its inner loop is a black box, and bootcamp principle #6
> is *no magic*. Forty minutes of doing it manually is what makes Phase 3 feel like
> relief instead of magic.

1. Create `reasoning_vs_standard.py`:

```python
"""Reasoning vs standard model: correctness, cost, and the faithfulness gap.

Raw SDK on purpose — see the note above. Model IDs come from models.json at the repo
root; verify them (and prices) against the provider's live docs before you spend.
"""
import os
import anthropic

client = anthropic.Anthropic()

# 5 prompts with checkable answers (2 trick, 3 straight).
# Checkable is the whole point: an exact target means you need no judge, and Module 10's
# lesson is that a judge which reads the reasoning will be fooled by it anyway.
CASES = [
    ("A bat and a ball cost $1.10. The bat costs $1.00 more than the ball. "
     "How much is the ball? Answer with just the amount.", "$0.05"),
    ("If it takes 5 machines 5 minutes to make 5 widgets, how long for "
     "100 machines to make 100 widgets? Answer with just the number of minutes.", "5"),
    ("What is 17 * 24? Answer with just the number.", "408"),
    ("A farmer has 17 sheep; all but 9 run away. How many remain? "
     "Answer with just the number.", "9"),
    ("How many days are in 3 normal (non-leap) years? "
     "Answer with just the number.", "1095"),
]


def run(model: str, thinking_budget: int | None = None) -> list[dict]:
    rows = []
    for prompt, target in CASES:
        kwargs = {
            "model": model,
            "max_tokens": 2000,
            "messages": [{"role": "user", "content": prompt}],
        }
        if thinking_budget:
            # Extended thinking. Param shape varies by provider AND version —
            # (verify for your version) against the provider docs.
            kwargs["thinking"] = {"type": "enabled", "budget_tokens": thinking_budget}
            kwargs["max_tokens"] = thinking_budget + 1000

        resp = client.messages.create(**kwargs)

        # Separate the thinking from the answer, and score ONLY the answer.
        # This is the module's entire lesson made mechanical: the reasoning is
        # evidence, not the result.
        answer = "".join(b.text for b in resp.content if b.type == "text")
        thinking = "".join(b.thinking for b in resp.content if b.type == "thinking")

        rows.append({
            "prompt": prompt[:40],
            "target": target,
            "answer": answer.strip(),
            "correct": target.lower() in answer.strip().lower(),
            "thinking_chars": len(thinking),
            "in_tokens": resp.usage.input_tokens,
            "out_tokens": resp.usage.output_tokens,   # includes thinking tokens
        })
    return rows


if __name__ == "__main__":
    for label, model, budget in [
        ("reasoning", "claude-sonnet-5", 4000),
        ("standard",  "claude-haiku-4-5", None),
    ]:
        rows = run(model, budget)
        n_ok = sum(r["correct"] for r in rows)
        out = sum(r["out_tokens"] for r in rows)
        print(f"\n{label:9s} {model}")
        print(f"  correct: {n_ok}/{len(rows)}   output tokens: {out}")
        for r in rows:
            mark = "PASS" if r["correct"] else "FAIL"
            print(f"    [{mark}] {r['prompt']:42s} -> {r['answer'][:18]!r}")
```

2. Run it and capture the numbers:

```bash
python reasoning_vs_standard.py | tee findings_raw.txt
```

> Pin real model snapshot IDs from `models.json` rather than a `-latest` alias. An alias
> silently redefines your baseline the day the provider ships an update — your numbers
> move and your git history says nothing changed. Never point an eval at a moving target.

3. **Deliverable** — commit `reasoning_vs_standard.py`, `findings_raw.txt`, and a
   `FINDINGS.md` table to `phase-0/lab-10-1/`:

| prompt | standard ✓/✗ | reasoning ✓/✗ | std tokens | reason tokens (incl. thinking) | trace agrees w/ answer? |
|---|---|---|---|---|---|

To fill the last column, print `thinking` for one trick prompt (add a `print(thinking)`
temporarily) and read it. For at least one case, paste the snippet where the **visible
reasoning disagrees with the final answer** — or confidently rationalizes a wrong one.

Then one paragraph, answering plainly: did the extra thinking buy correctness, and at
what token multiple? Note that `out_tokens` on the reasoning run *includes* the thinking
you were never shown — which is precisely why "it only wrote three words" is not a cost
argument.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Grading the thinking trace as "the reasoning" | Scores swing with prose style, not correctness | Score only the final answer (verifier or rubric on outcome). |
| Letting the judge read the CoT | Confident wrong answers pass; judge inherits model confidence | Strip thinking before the judge; judge the answer + independent key. |
| Ignoring reasoning tokens in cost | "Cheap" model blows the budget; compressor savings overstated | Add `reasoning_tokens` to the ledger: cost = input + thinking + output. |
| Fixed timeout from standard-model assumptions | Flaky timeouts on hard prompts | Budget latency for thinking; record per-call latency, alert on p95. |
| Assuming more thinking always wins | Doubled cost, flat accuracy | Sweep the thinking budget/effort; plot accuracy-vs-cost, pick the knee. |
| Trusting CoT to detect cheating/misalignment | Reward hacks invisible (verbalized <2%) | Detect via behavior (answer flips on injected hints), not the monologue. |

### ❓ Quiz

1. A reasoning model's chain-of-thought is fluent and detailed. Does that make it trustworthy as an explanation of the answer? *(No — legible ≠ faithful; unfaithful traces are often longer, and reveal rates are frequently low, e.g. ~25% for Claude 3.7 Sonnet in the Anthropic hint study.)*
2. Why must reasoning tokens appear in your cost model even when you can't read them? *(They're billed — typically as output tokens — so omitting them undercounts cost and overstates any compression savings.)*
3. You hand a confident-but-wrong reasoning trace to your LLM judge and the wrong answer passes. What's the structural fix? *(Don't show the judge the trace; grade the final answer against an independent rubric/key, or use a programmatic verifier.)*
4. Name one *legitimate* use of the visible trace for a tester. *(Triage/clustering failures, or hint-leakage probes — it raises hypotheses; only an independent verifier confirms them.)*
5. For an arithmetic task, where should the correctness signal come from — the model's thinking or the scorer? *(The scorer, comparing the final answer to the target; never the thinking. This holds in any framework — it's a property of what a chain-of-thought is, not of the tool you score with.)*

### 📚 Resources

- **Anthropic — "Reasoning models don't always say what they think"** (anthropic.com/research/reasoning-models-dont-say-think): readable summary of the reveal-rate numbers; the empirical case for not trusting CoT.
- **arXiv:2505.05410 — *Reasoning Models Don't Always Say What They Think*** (Chen et al., Anthropic): the full paper behind the hint-injection method you'll mimic in faithfulness probes.
- **Claude extended thinking docs** (platform.claude.com/docs/en/docs/build-with-claude/extended-thinking): exact `thinking` config, `budget_tokens` vs adaptive/effort, and how `thinking` blocks are billed — your API ground truth.
- **Inspect AI docs** (inspect.aisi.org.uk): the harness you'll adopt in **Phase 3**. Worth a skim now to see what you're doing by hand — don't install it yet.
- **Karpathy — "Deep Dive into LLMs like ChatGPT"** (youtube.com/watch?v=7xTGNNLPyMI): the RL/thinking section explains *why* these traces emerge and why they aren't faithful logs.

### ✅ Checkpoint

**Module 10 complete when:** `reasoning_vs_standard.py` plus both `logs/` dirs and `FINDINGS.md` are committed to your repo, the table shows correctness **and** reasoning-token cost for a reasoning vs. a standard model across the 5 prompts, and you've documented at least one prompt where the visible reasoning disagreed with (or falsely rationalized) the final answer.

---

## 🏆 Phase 0 Capstone — Provider Comparison CLI (~7 h)

Build a small but real CLI tool: **`compare-llms`**.

### What it does

```bash
$ compare-llms "Write a SQL query to find inactive users."

╭──────────────────────────────────────────────────────────────────────╮
│ Provider Comparison                                                  │
├──────────┬─────────────────┬─────────┬──────────┬────────┬──────────┤
│ Provider │ Model           │ Latency │ Tokens   │ Cost   │ Schema OK│
├──────────┼─────────────────┼─────────┼──────────┼────────┼──────────┤
│ OpenAI   │ gpt-4o-mini     │ 412ms   │  87/142  │ $0.0001│ ✓        │
│ Anthropic│ claude-haiku-4-5│ 587ms   │  91/156  │ $0.0009│ ✓        │
│ Google   │ gemini-2.5-flash│ 312ms   │  88/138  │ $0.0001│ ✓        │
╰──────────┴─────────────────┴─────────┴──────────┴────────┴──────────╯

Verdict: Gemini wins on cost and latency; outputs are semantically equivalent.

Full responses saved to ./compare-output-2026-06-23-12-30.json
```

### Requirements

- [ ] Calls all 3 providers (OpenAI, Anthropic, Gemini)
- [ ] Reports latency, tokens (in/out), cost in USD
- [ ] If prompt mentions JSON, asks model for structured JSON output and validates schema; reports `Schema OK` column
- [ ] Streams responses (so user sees progress)
- [ ] Saves full results to a timestamped JSON file
- [ ] Has a `--repeat N` flag that runs N times per provider and reports mean ± stddev
- [ ] Has a `--cache` flag that uses Anthropic prompt caching for repeat runs
- [ ] Configurable via env vars (model IDs, pricing)
- [ ] README explaining install, usage, examples
- [ ] At least 3 unit tests (use `pytest`)

### How to grade yourself

| Criterion | Pass bar |
|---|---|
| Works end-to-end | All three providers respond, table renders |
| Cost math is correct | Hand-verify against provider docs |
| Repeat runs show variation | `--repeat 5` shows stddev > 0 even at temp=0 |
| README is reproducible | A stranger can `git clone && pip install -e . && compare-llms "..."` |
| Tests pass in CI | GitHub Actions workflow passes |

### Submit

Push to a public GitHub repo, e.g., `github.com/YOUR-USERNAME/compare-llms`.

Add the link to your bootcamp portfolio (you'll create that in Phase 8,
but track the URL now in `phase-0/PORTFOLIO_LINKS.md`).

---

## ✅ Ready for Phase 1?

Check every box honestly. If any is "no", stay here.

- [ ] I can call OpenAI, Anthropic, and Gemini APIs without looking up docs each time
- [ ] I can explain (without notes) what tokens, temperature, max_tokens, top_p, and prompt caching do
- [ ] I have personally seen the same prompt at `temperature=0` produce different outputs
- [ ] I can use structured outputs / function calling in both OpenAI and Anthropic
- [ ] I have built a multi-step tool-calling agent that handles 2+ tools
- [ ] I can measure TTFT, latency, tokens/sec
- [ ] I have triggered at least 5 of the 8 bug classes on purpose and documented them
- [ ] My capstone CLI tool is on public GitHub with README + tests
- [ ] I have spent at least $5 on API calls (proves you ran the labs)
- [ ] I'm comfortable saying "I'd describe LLMs as ..." to a hiring manager
- [ ] I can explain why reasoning-model evals score the outcome, not the visible thinking trace

All boxes checked? → **[Phase 1 — Agentic Dev-Tool Mastery](./phase-01-agentic-toolchain.md)**

Any unchecked? → re-do the relevant module. Phase 1 assumes Phase 0 is in
your fingers.

---

## 📚 Resources for this phase

### Free, must-read
- **Anthropic Prompt Engineering** — https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview
- **OpenAI Cookbook** — https://cookbook.openai.com/
- **Simon Willison's LLM tag** — https://simonwillison.net/tags/llms/
- **Prompt Engineering Guide** — https://www.promptingguide.ai/
- **One Useful Thing** (Ethan Mollick) — how to use AI as a practical lever in everyday work; the best "mindset" read for someone new to AI — https://www.oneusefulthing.org/

### Free, watchable
- **Andrej Karpathy "Let's build GPT"** (2h, YouTube) — https://www.youtube.com/watch?v=kCc8FmEb1nY
- **DeepLearning.AI short course "Building Systems with the ChatGPT API"** (free) — https://www.deeplearning.ai/short-courses/building-systems-with-chatgpt/

### Reference (bookmark)
- **Anthropic model + pricing docs** — https://docs.anthropic.com/en/docs/about-claude/models
- **OpenAI model docs** — https://platform.openai.com/docs/models
- **Pricing comparison** — https://artificialanalysis.ai/

### Paid but worth it
- **"Hands-On Large Language Models"** by Alammar & Grootendorst (O'Reilly, ~$40) — best book for engineers entering LLMs in 2024+

---

## 🧑‍🏫 Instructor notes (if you're teaching this)

### Pacing
- Modules 1–5: spend more time, lots of "wait, what?" moments for first-timers
- Modules 6–8: faster, mostly hands-on
- Module 9: slowest — let learners chew on bug examples, share their finds

### Common student blockers
- API key setup (especially corporate firewalls) — pre-flight check before Day 1
- Pydantic syntax (if they haven't used it) — show 5-min crash course
- The "wait, `temperature=0` isn't deterministic?" moment — this needs **time** to settle. Don't rush.

### Live demo tips
- **Have backup API keys** in case yours hits rate limits live
- **Pre-record the streaming demo** as fallback (sometimes APIs lag)
- **Pre-run cost-heavy demos** and replay from saved JSON
- **For Module 9, curate your bug examples** — students get demoralized if every triggered bug is "weak"

### Grading rubric for the capstone
| Criterion | Weight | Pass | Excellent |
|---|---|---|---|
| Works | 30% | Runs without crash | Handles edge cases (empty prompt, network failure) |
| Cost accuracy | 20% | Within 10% of hand-calculation | Updates pricing from config file |
| Repeat + stats | 20% | Mean + stddev shown | Confidence intervals shown |
| Caching | 10% | `--cache` flag works | Reports cost savings explicitly |
| Tests | 10% | 3+ tests pass | Tests cover error cases |
| Docs | 10% | Working README | README has examples + screenshots |

---

**Phase 0 complete. You're ready for Phase 1.**

→ [Phase 1 — Agentic Dev-Tool Mastery](./phase-01-agentic-toolchain.md)
