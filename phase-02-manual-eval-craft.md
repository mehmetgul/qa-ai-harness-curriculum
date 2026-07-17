# Phase 2 — Manual Eval Craft

> **Bootcamp Phase 2** · 4 weeks · ~39 hours · 11 modules + capstone
> **Prereq:** Phase 0 complete (you can call OpenAI/Anthropic/Gemini from Python and recognize the 8 bug classes). Phase 1 (Agentic Dev-Tool Mastery) is strongly recommended — you'll use Claude Code, skills, and subagents to build every eval and harness from here on.

---

## 👋 Welcome to Phase 2

Phase 0 was "use the product." Phase 2 is "**measure** the product."

You're about to do the AI equivalent of what manual exploratory testers do in
classical QA: by hand, you'll define what "correct" means, score hundreds of
outputs, find the patterns, and produce a report that an engineering team
would actually act on.

This is the hardest mental shift in the bootcamp. Most engineers want to skip
straight to "automate it" (Phase 3). **Don't.** Automated evals built on bad
methodology are worse than no evals — they look credible while lying to you.
By the end of Phase 2 you will have hand-graded so many outputs that you'll
*feel* when a scoring function is wrong.

### 🎯 What you'll be able to do at the end of this phase

- Design an eval dataset that is honest and useful (not just impressive)
- Pick the right scoring method for each task type (exact / property / reference / judge / human)
- Write LLM-as-judge prompts that don't lie to you (bias-controlled + calibrated)
- Compare 2+ models with statistical rigor using the **three-arm design**
- Run a McNemar's significance test and interpret the result
- Cluster failures into actionable categories
- Produce a written eval report that a hiring manager would respect

### ⏱️ Time budget

| Modules | Hours |
|---|---|
| Module 1 — What an eval actually is | 1.5 h |
| Module 2 — The five scoring methods | 2 h |
| Module 3 — The three-arm design | 2 h |
| Module 4 — LLM-as-judge & bias control | 4 h |
| Module 5 — Sample sizing & statistics | 2.5 h |
| Module 6 — Dataset curation | 3 h |
| Module 7 — Build your first eval runner | 4 h |
| Module 8 — Failure analysis | 3 h |
| Module 9 — The honest eval report | 1 h |
| Module 10 — Statistical validity: clustered SE & error analysis | 2.5 h |
| Module 11 — Mapping evals to ISO 25010 & NIST GenAI | 1.5 h |
| **Capstone — Published eval report** | 12 h |
| **Total** | **39 h** |

### 🧰 What to have open while learning

- Terminal + VS Code
- Your `phase-0/` repo from Phase 0 (you'll extend it into `phase-2/`) — note this is
  the provider-comparison CLI, not Phase 1's `.claude` toolkit
- A reading tab open on **Hamel Husain's eval blog**: https://hamel.dev/blog/posts/evals/
- The worked example in this repo at **`examples/three-arm-eval/`** — ~200 LOC, no
  dependencies, no API keys. Run it with `python eval.py`. We dissect it in Modules 1
  and 3.

### 💰 API cost budget for this phase

| Item | Est. cost |
|---|---|
| Module 7 first eval run (30 cases × 3 models) | ~$0.50 |
| Three-arm experiment (30 × 3 × 3 = 270 calls) | ~$2 |
| LLM-as-judge calibration | ~$1 |
| Capstone full run + judge | ~$5 |
| **Total Phase 2** | **~$10** |

Keep your OpenAI dashboard open the whole phase. You'll calibrate your sense
of "what an eval costs."

---

## Module 1 — What an Eval Actually Is (~1.5 h)

> 🎥 *Video module — recommended length: 18 min*

### 🪝 The hook

Open ChatGPT (or Claude, or any LLM you used in Phase 0) and ask the same
question three times:

> *"Write a SQL query to find users who signed up in the last 7 days."*

You'll get three different answers. Maybe all correct. Maybe one wrong.
Maybe two equally good but stylistically different.

Now answer:

- **Which one is best?**
- **By what definition?**
- **How would you prove your answer to a skeptical manager?**

If you can't answer those three questions, you don't have an eval — you have
a vibe.

### 🧠 The 60-second answer

An **eval** is four things glued together:

| Part | What it is | Example |
|---|---|---|
| 1. **Input** | A prompt (or conversation) | "Find users who signed up in the last 7 days" |
| 2. **System under test** | A model, prompted model, or agent | GPT-4o-mini with your system prompt |
| 3. **Expected behavior** | The definition of "correct" | The SQL returns exactly the rows for the last 7 days |
| 4. **Scorer** | Code or judge that decides pass/fail | `run_sql(expected) == run_sql(actual)` |

A **suite** is a collection of evals over the same domain (e.g., "30 SQL
queries"). A **harness** (Phase 5) is the infrastructure that runs suites at
scale across models, arms, and time.

> **Memorize this:** Eval = Input + SUT + Expected + Scorer. If any of the
> four is missing or fuzzy, your "eval" is theater.

### 🧪 Why testers care

This is just **test cases for AI**, with two new wrinkles:

| Classical test case | AI eval |
|---|---|
| `assert add(2, 2) == 4` | `assert score(model("explain 2+2"), expected) >= 0.8` |
| Deterministic | Stochastic — same input, different output |
| Pass/fail | Often a continuous score (0.0–1.0) |
| Oracle is obvious (the spec) | Oracle is fuzzy (what does "good summary" mean?) |
| Failure = bug in code | Failure could be model, prompt, scorer, judge, *or* eval design |

The first three exercises in Phase 2 exist to teach you not to confuse
those last five failure modes.

### 🧠 Deep dive: the SUT boundary problem

In classical testing, the **System Under Test** is well-defined: a function,
a class, a service. In AI evals, the SUT boundary is your single biggest
design choice. Examples for "SQL generation":

| SUT boundary | What you're measuring |
|---|---|
| Just the raw model (`gpt-4o-mini`, no system prompt) | Model's baseline SQL capability |
| Model + your system prompt | Your prompt engineering value |
| Model + prompt + post-processing (extract SQL from markdown) | Your full pipeline |
| Model + prompt + retry-on-error loop | Your agent's reliability |
| Whole product (UI → API → model → DB → result rendering) | End-user experience |

**Each is a valid eval. Each measures a different thing.** Confusing them is
the #1 reason "I added a system prompt and pass-rate went up 30%!" claims
are usually wrong — they didn't fix the SUT boundary across arms.

> **Heuristic:** the smallest SUT you can vary in your experiment is usually
> the right one. Want to test a prompt change? SUT = model + prompt, with
> identical post-processing on both arms.

### 🎥 DEMO — anatomy of one real eval

Open `examples/three-arm-eval/` in this repo. Run it first — it needs no keys and
no installs:

```bash
cd examples/three-arm-eval && python eval.py
```

Now read the four parts, each deliberately in its own place:

- **Input** → `TASKS` in `dataset.py` — the questions the SUT is asked
- **SUT** → `run_arm()` in `sut.py` — the system under test, here a deterministic fake
- **Expected** → the `expected` field on each `Task`
- **Scorer** → `score()` in `eval.py` — the code that decides pass or fail

Notice there isn't a single `assert`. The whole eval is **structured data + scoring
code**. That's the pattern you're learning.

Notice also that the four parts are *separable*: `dataset.py` has no idea what the SUT
is, and `sut.py` has no idea how it will be scored. That separation is not tidiness —
it's what lets you swap the system under test without rewriting the questions, and
re-score a captured run without paying to re-run it. You'll build a harness on exactly
that seam in Phase 4.

### 🧪 LAB 1.1 — Map an eval you've already done unconsciously

Pick something you've recently asked ChatGPT/Copilot to do where you decided
the answer was "good" or "bad." (e.g., wrote a regex, summarized a doc,
generated a function.)

Create `phase-2/lab-1-1-eval-map.md` and fill in the four parts:

```markdown
## My informal eval

- **Input:** [paste the actual prompt you sent]
- **SUT:** [which model, with what context]
- **Expected behavior:** [in plain English — what made it "good"?]
- **Scorer:** [how did you decide it was good? Did you run the regex? Read it?]

## Could I automate this scorer?
- [yes/no, why]

## If not, what kind of judgment was I doing?
- [exact match / property / similarity to a reference / quality judgment / safety]
```

**Why this matters:** every eval you build for the rest of your career will
start by answering these exact five questions. Practice them on something
you already care about.

### ❓ Quiz

1. What are the four parts of an eval?
2. What is the difference between a suite and a harness?
3. What's the SUT boundary problem in one sentence?
4. Give an example of two evals on the same model that would give different pass-rates because the SUT boundary differs.
5. Why is the same input producing different outputs a property of AI evals, not a bug in your test setup?

✅ **Checkpoint:** if you wrote out lab 1.1 and answered all 5 quiz questions
without scrolling back, you're ready for Module 2.

---

## Module 2 — The Five Scoring Methods, Ranked (~2 h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

Score these three SQL outputs against the expected
`SELECT * FROM users WHERE created_at >= NOW() - INTERVAL '7 days';`

```sql
-- Output A
SELECT * FROM users WHERE created_at >= NOW() - INTERVAL '7 days';

-- Output B
SELECT id, email, name, created_at FROM users
WHERE created_at > CURRENT_DATE - 7;

-- Output C
SELECT u.* FROM users u WHERE u.created_at >= NOW() - INTERVAL '7 days'
ORDER BY u.id;
```

Are they pass or fail?

- **Exact string match:** A passes, B and C fail. ❌ Useless.
- **Run both queries and compare result sets:** A and C pass, B may or may
  not (different columns, off-by-one on date math). ✅ Better.
- **LLM judge "are these semantically equivalent?":** all three probably
  pass. ✅ Best for some cases, ❌ slow and expensive.

The scoring method **is** the eval. Picking the wrong one is the most
common eval failure.

### 🧠 The 60-second answer — the five methods

From most reliable to least, use the highest you can get away with:

| # | Method | When to use | Cost | Reliability |
|---|---|---|---|---|
| 1 | **Programmatic exact match** | One correct value (classifier, deterministic transform) | Free | Perfect when applicable |
| 2 | **Programmatic property check** | Output must satisfy a property (valid JSON, executable code, sorted list, matching regex) | Free | High |
| 3 | **Reference-based metric** | Compare to gold (BLEU, ROUGE, embedding similarity) | Cheap | Medium — gameable |
| 4 | **LLM-as-judge** | Requires judgment (summary quality, helpfulness, tone) | $$ | Medium — bias-prone |
| 5 | **Human review** | High-stakes or subtle judgment (safety, complex reasoning) | $$$ | High but slow |

> **Heuristic:** if you can write a Python function that decides pass/fail,
> do that. Save LLM-as-judge for when you genuinely can't.

### 🧠 Deep dive: why "exact match" is rare in real evals

Most production AI tasks fail the exact match test because:

- Natural language has dozens of correct phrasings of the same answer
- Code has formatting freedom (whitespace, identifier names, equivalent constructs)
- Even structured outputs (JSON) have key-order variability

So you usually drop down one or two levels:

- For **code**: run it and check behavior (level 2)
- For **JSON**: parse it and compare structurally (level 2)
- For **summaries**: embedding similarity to reference (level 3) + judge for fluency (level 4)
- For **classification**: exact match on the label only (level 1)

### 🎥 DEMO — five scorers for "SQL: top 5 products by revenue this quarter"

Create `phase-2/demos/scorers.py`:

```python
"""Five scoring methods for the same SQL eval task."""
import sqlite3
import re
import os
from openai import OpenAI

EXPECTED_SQL = """
SELECT name, SUM(price * quantity) AS revenue
FROM products p JOIN order_items oi ON oi.product_id = p.id
WHERE oi.created_at >= date('now','start of month','-2 months')
GROUP BY name ORDER BY revenue DESC LIMIT 5;
"""

def setup_db():
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
        CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL);
        CREATE TABLE order_items (id INTEGER PRIMARY KEY, product_id INTEGER,
                                  quantity INTEGER, created_at DATE);
        INSERT INTO products VALUES
            (1,'Widget',10.0),(2,'Gadget',20.0),(3,'Thingamajig',5.0),
            (4,'Doohickey',50.0),(5,'Whatsit',15.0),(6,'Gizmo',8.0);
        INSERT INTO order_items VALUES
            (1,1,3,'2026-04-15'),(2,2,5,'2026-05-01'),(3,3,10,'2026-05-15'),
            (4,4,2,'2026-06-01'),(5,5,4,'2026-06-10'),(6,6,7,'2026-06-15');
    """)
    return conn

def score_1_exact(actual: str) -> bool:
    return actual.strip() == EXPECTED_SQL.strip()

def score_2_property(actual: str) -> bool:
    """Property: it's valid SQL, has LIMIT, has ORDER BY DESC."""
    if not re.search(r"\bLIMIT\s+5\b", actual, re.I): return False
    if not re.search(r"\bORDER\s+BY\b.*\bDESC\b", actual, re.I | re.S): return False
    try:
        conn = setup_db()
        conn.execute(actual)
        return True
    except sqlite3.Error:
        return False

def score_3_resultset(actual: str) -> bool:
    """Run both, compare result sets."""
    try:
        conn = setup_db()
        expected_rows = conn.execute(EXPECTED_SQL).fetchall()
        actual_rows = conn.execute(actual).fetchall()
        return [tuple(r) for r in expected_rows] == [tuple(r) for r in actual_rows]
    except sqlite3.Error:
        return False

def score_4_judge(prompt: str, actual: str) -> dict:
    """LLM-as-judge for idiomatic SQL."""
    client = OpenAI()
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"""Score this SQL on a 1-5 scale for correctness and idiomaticity.
User asked: {prompt}
SQL: {actual}
Respond with JSON: {{"score": <1-5>, "reasoning": "<one sentence>"}}"""}],
        response_format={"type": "json_object"},
    )
    import json
    return json.loads(resp.choices[0].message.content)

def score_5_human(actual: str) -> str:
    """Human review — print and prompt for grade."""
    print(f"\n--- SQL to review ---\n{actual}\n---")
    return input("Grade (pass/fail/partial): ").strip().lower()


if __name__ == "__main__":
    sample = """
    SELECT name, SUM(price * quantity) AS revenue
    FROM products JOIN order_items ON order_items.product_id = products.id
    WHERE order_items.created_at >= date('now','start of month','-2 months')
    GROUP BY name ORDER BY revenue DESC LIMIT 5;
    """
    prompt = "Top 5 products by total revenue this quarter"
    print("1. Exact match:    ", score_1_exact(sample))
    print("2. Property check: ", score_2_property(sample))
    print("3. Result set:     ", score_3_resultset(sample))
    print("4. Judge:          ", score_4_judge(prompt, sample))
    # Skip method 5 in demo
```

Run it: `python phase-2/demos/scorers.py`

✅ **You should see:**
- Method 1 = `False` (whitespace differs from constant)
- Method 2 = `True`
- Method 3 = `True`
- Method 4 = something like `{"score": 5, "reasoning": "..."}`

**Read the output and ask yourself:** which method would you ship to
production CI? Which would you ship for a high-stakes audit?

### 🧪 LAB 2.1 — Score the same output five ways

Pick **one** input from your Phase 0 work (or use the SQL above). Get **one**
output from one model. Write a scorer for each of the 5 methods (where
possible — sometimes method 1 doesn't apply).

Create `phase-2/lab-2-1-five-scorers.md` and document:

- For each method: does it apply? Pass or fail? Why?
- Which method gave the most informative result?
- Which gave the most misleading?
- Which would you use in a CI gate? In a release decision?

**Time budget:** 60 min. If you go over, you're over-engineering — the point
is to *feel* the trade-offs, not build production scorers.

### 🐛 Common mistakes in Module 2

| Mistake | Symptom | Fix |
|---|---|---|
| Using exact match on natural language | 90% of correct answers fail | Drop to property check or judge |
| Comparing result sets without ORDER BY | Flaky pass/fail depending on DB ordering | Sort both sides or compare as sets |
| LLM judge with no rubric | Scores feel random | Always provide an explicit 1-5 rubric with anchor examples |
| Embedding similarity for code | "Refactored to one-liner" scores near 0 even when correct | Use property + execution check instead |
| Mixing methods within one suite | Can't compare scores across cases | Each suite uses one method; subscore extra dimensions separately |

### ❓ Quiz

1. Rank the five methods from most to least reliable.
2. Which method is "almost free in CPU but useless 90% of the time for natural language tasks"?
3. Why is reference-based scoring (BLEU/ROUGE/embedding) "gameable"?
4. Give one example where you would use method 5 (human review) even though it's expensive.
5. You used embedding similarity to score "summarize this article." Scores are high but users hate the summaries. What likely went wrong?

✅ **Checkpoint:** lab 2.1 committed + quiz answers correct → continue to Module 3.

---

## Module 3 — The Three-Arm Design (~2 h)

> 🎥 *Video module — recommended length: 20 min*

### 🪝 The hook

A blog post claims: *"Our new prompt boosted pass-rate from 50% to 80%! A
60% improvement!"*

You're suspicious. You ask: **"What was the prompt before?"**

Author: *"Nothing — we just sent the user's question."*

You ask: **"What if you'd added literally any system prompt, like 'be helpful and answer concisely'?"**

Author: *"...we didn't try that."*

That blog post is **wrong**, even if every number is real. They measured
"any prompt vs. no prompt," not "**our** prompt vs. **any** prompt."

This is the single most common — and most embarrassing — mistake in
eval reports. Phase 2 immunizes you against it.

### 🧠 The 60-second answer

Always run **three arms**, never two:

| Arm | What it is | What it controls for |
|---|---|---|
| **`baseline`** | No instruction at all — just the raw user query | What the model does out of the box |
| **`control`** | A *generic* instruction ("Answer concisely. Be helpful.") | The "any prompt is better than nothing" effect |
| **`treatment`** | Your *specific* intervention (e.g., the full caveman system prompt) | What you actually built |

Your headline finding must be **treatment > control**, not just **treatment
> baseline**. Otherwise you're measuring the wrong thing.

> **Memorize:** "Treatment beats baseline" means nothing. "Treatment beats
> control" means your specific intervention is doing real work.

### 🧠 Deep dive — why three arms aren't enough sometimes

For some experiments you'll want **four or more arms**:

- **`prior_art`** — competing approach (e.g., another open-source prompt
  doing the same thing). Lets you claim "ours is better than the existing
  best," not just "better than nothing."
- **`ablation`** — your treatment with one component removed (e.g., caveman
  without the "auto-clarity exceptions" rules). Lets you claim "this
  specific part of our prompt is pulling weight."
- **`prompt_length_control`** — a placebo prompt of the same token length
  as treatment but with neutral content. Controls for "longer prompts
  steer behavior" effects.

For your capstone, **three arms is the minimum**. If you're publishing a
result, add `prior_art` or `ablation`.

### 🎥 DEMO — watch a two-arm read lie to you

Don't take the three-arm rule on faith. Run the experiment:

```bash
cd examples/three-arm-eval && python eval.py
```

The system under test is a **deterministic fake** — `sut.py` hard-codes exactly how
good each arm is, so you already know the true answer before you start. That's the
point: it lets you check whether the *methodology* recovers a truth you planted.

Read the output. The vendor's headline is **+40pp** (treatment vs baseline). The
technique's real contribution is **+2.5pp** (treatment vs control). The script says it
plainly: **94% of that headline is prompt length, not technique.** A two-arm study
cannot separate those two numbers — it reports the +40 and stops.

Then open `sut.py` and read the `PROMPTS` dict. Notice what makes the control honest:
it's **length-matched** (~28 words vs treatment's ~29) but content-free. It tells the
model to be careful without telling it *how*. Get that wrong — a 5-word control against
a 200-word treatment — and you've measured prompt length while believing you measured
your idea.

One more thing to notice, and it's the uncomfortable one. The rigged skill levels are
50/78/80, but the eval *observes* 42.5/80/82.5. Nothing is broken — that's sampling
noise at N=40, and it's big enough to inflate the headline from +30pp to +40pp. Even
with a rigged, deterministic SUT whose true effect you planted yourself, forty cases
misread the result by ten points. Hold that thought until Module 5.

Methodology is what forces honesty. Yours will too.

### 🧪 LAB 3.1 — Reproduce the three-arm shape

Pick any prompt-engineering blog post you've read in the last month. Find
their headline claim ("X improved Y by Z%"). Now write
`phase-2/lab-3-1-arm-audit.md` answering:

1. What was their **baseline**? (often: nothing, or the raw model)
2. Did they have a **control**? (a *generic* prompt of similar style/length)
3. What was their **treatment**?
4. If they had no control, what's the strongest alternative explanation for
   their headline number that they failed to rule out?

Find at least one post per week of Phase 2 to audit this way. You're
training your nose to smell propaganda.

### 🧪 LAB 3.2 — Design your three arms

For the domain you'll pick in Module 6, draft your three system prompts in
`phase-2/arms.yaml`:

```yaml
baseline: ""
control: |
  You are a helpful assistant. Answer concisely.
treatment: |
  [Your real intervention — to be filled in. Maybe a domain-specific
   system prompt, maybe a CoT scaffold, maybe a tool-use rubric.]
```

Don't write `treatment` yet — you'll iterate on it in Phase 2's later
modules. But commit baseline + control now so you can't fudge them later.

### 🐛 Common mistakes in Module 3

| Mistake | What goes wrong |
|---|---|
| Skipping the control arm entirely | You can't tell if your prompt or any prompt did the work |
| Control arm reads like treatment-lite | You're measuring degrees of treatment, not "treatment vs not-treatment" |
| Different SUT boundaries across arms | E.g., adding retry logic to treatment but not control — confounded |
| Adjusting baseline mid-experiment | Now you're measuring iteration, not the original claim |
| Reporting `(treatment - baseline) / baseline` as the headline | Inflates the effect; use `(treatment - control)` and report the absolute lift |

### ❓ Quiz

1. What's the difference between the **control** and **baseline** arms?
2. Why is "treatment > baseline" insufficient for a publication-grade claim?
3. Name two extra arms you'd add for a paper-quality eval.
4. The blog post said "+30% pass-rate from our new prompt." After running their experiment with all three arms, you find: baseline = 50%, control = 78%, treatment = 80%. What's the real story?
5. Why must SUT boundaries be identical across all three arms?

✅ **Checkpoint:** `phase-2/arms.yaml` exists with baseline + control filled in. Move to Module 4.

---

## Module 4 — LLM-as-Judge & Bias Control (~4 h)

> 🎥 *Video module — recommended length: 28 min*

### 🪝 The hook

You'll use LLM-as-judge a lot in the rest of your career. **Most people use
it wrong.** Quick demo of the problem:

1. Get two outputs (call them A and B) for the same prompt.
2. Ask GPT-4o-mini: "Which is better, A or B?" → it picks A.
3. Swap them, ask the same model: "Which is better, A or B?" → it picks A again.

The judge picked the answer in **position A both times**, regardless of
content. That's **position bias**, and it's probably affected most "we
LLM-judged our results!" claims you've ever read.

LLM judges have at least **five named biases**. Phase 2 teaches you to
control them.

### 🧠 The 60-second answer — five biases of LLM judges

| Bias | Symptom | Mitigation |
|---|---|---|
| **Position bias** | Judge favors A or B regardless of content | Run each comparison **twice with positions swapped**; only count as a win if A wins both ways |
| **Self-preference** | GPT-judge prefers GPT-generated text; Claude prefers Claude's | Use a **different model family** as judge than the model under test, or use multiple judges |
| **Length bias** | Longer answers seen as more thorough → higher score | Anchor the rubric to factual correctness only; report length as a separate metric |
| **Style bias** | Confident, fluent answers score higher even when wrong | Rubric must say "score 1 if confidently wrong" and include an example |
| **Refusal bias** | Judge sometimes refuses to grade ("I can't compare these") | Use a permissive judge, prompt for "score even if uncertain," fall back to human |

Build at least **position swap** and **judge-from-different-family** into
every judge harness from day one. They're the highest-leverage mitigations.

### 🧠 Deep dive — when LLM-as-judge is appropriate

LLM judges are good at:
- "Which of these two summaries captures the article better?"
- "Is this answer factually consistent with this source?"
- "Does this response refuse the user's request? Y/N"
- "Score this code's readability 1-5"

LLM judges are **bad** at:
- Math / arithmetic (use code execution)
- Code correctness (run the code)
- Factual recall on specifics (use a reference)
- Anything you could solve with a regex or property check

> **Heuristic:** if a programmatic check is possible, use it. Drop to a
> judge only for genuinely fuzzy judgment.

### 🧠 Deep dive — pairwise vs pointwise judges

- **Pointwise:** judge sees one output, gives it a 1-5 score
  - Pros: simple, no position bias
  - Cons: scores drift across cases ("a 4 from last week ≠ a 4 today"); less sensitive
- **Pairwise:** judge sees two outputs side by side, picks a winner
  - Pros: much more discriminating; position swap is a clean mitigation
  - Cons: position bias, transitivity issues (A>B, B>C, but C>A possible)

For **A/B comparisons** (your three-arm experiments): use pairwise.
For **absolute scoring** (CI thresholds, longitudinal tracking): use pointwise.

### 🎥 DEMO — build a position-swap pairwise judge

Create `phase-2/demos/pairwise_judge.py`:

```python
"""Pairwise judge with position-swap and cross-family bias control."""
import json

# The SUT wrote SQL with an OpenAI model, so the judge is a CLAUDE model.
# This is the self-preference mitigation from the table above, in code: a GPT judge
# scoring GPT output reliably flatters it. Different family, on purpose.
#
# If you only have one provider's key, say so in your report's Limitations section
# and treat every margin under a few points as unreadable. An un-mitigated judge is
# not a cheaper judge — it is a judge with an unknown bias in an unknown direction.
#
# Model IDs live in models.json at the repo root. Verify them (and the prices)
# against the provider's live docs before you spend anything — see Phase 4 Module 13.
from anthropic import Anthropic

judge_client = Anthropic()
JUDGE_MODEL = "claude-sonnet-5"      # judge  — Anthropic family
SUT_MODEL = "gpt-4o-mini"            # system under test — OpenAI family

JUDGE_PROMPT = """You are evaluating which SQL query better answers the user's question.

Schema:
{schema}

User's question: {question}

OPTION A:
{a}

OPTION B:
{b}

Criteria (apply in order):
1. Correctness (does it answer the question?)
2. Idiomaticity (clean, uses appropriate constructs)
3. Efficiency (no unnecessary work)

Respond with JSON: {{"winner": "A" or "B" or "tie", "reasoning": "<one sentence>"}}"""


def judge_once(schema: str, question: str, a: str, b: str) -> dict:
    """One judgment call — cross-family, but no position control yet.

    Note this uses JUDGE_MODEL rather than a hardcoded string. That sounds pedantic
    until you realise a hardcoded judge model is how a "cross-family" judge quietly
    becomes a same-family one six months later, with the comment still claiming
    otherwise. The model is a parameter of the experiment; record it like one.
    """
    resp = judge_client.messages.create(
        model=JUDGE_MODEL,
        max_tokens=512,
        messages=[{"role": "user", "content": JUDGE_PROMPT.format(
            schema=schema, question=question, a=a, b=b)}],
    )
    return json.loads(resp.content[0].text)


def judge_with_swap(schema: str, question: str, a: str, b: str) -> dict:
    """Position-swap mitigation: A wins only if A wins in both orderings."""
    forward = judge_once(schema, question, a, b)
    backward = judge_once(schema, question, b, a)
    # In backward, "A" means the original B
    if forward["winner"] == "A" and backward["winner"] == "B":
        return {"winner": "A", "agreement": True, "forward": forward, "backward": backward}
    if forward["winner"] == "B" and backward["winner"] == "A":
        return {"winner": "B", "agreement": True, "forward": forward, "backward": backward}
    return {"winner": "tie", "agreement": False, "forward": forward, "backward": backward}


if __name__ == "__main__":
    schema = "users(id, email, created_at)"
    q = "Find users who signed up in the last 7 days"
    # Two candidate answers your SUT produced earlier, for the same question.
    a = "SELECT * FROM users WHERE created_at >= NOW() - INTERVAL '7 days';"
    b = "SELECT id, email FROM users WHERE created_at > CURRENT_DATE - 7;"

    # Print the provenance with the verdict, always. A judgment without the judge
    # model recorded next to it is unreproducible six months later, when both models
    # have been silently retired and you cannot explain your own numbers.
    print(f"SUT:   {SUT_MODEL}  (wrote both candidates)")
    print(f"Judge: {JUDGE_MODEL}  (different family — self-preference control)\n")

    print("Single judgment:")
    print(judge_once(schema, q, a, b))

    print("\nWith position-swap:")
    print(judge_with_swap(schema, q, a, b))
```

Run it three times. ✅ **You should see:** the single judgment may flip
between runs. The position-swap version is much more stable, and will
return `tie` for genuinely close cases instead of forcing a winner.

### 🧪 LAB 4.1 — Calibrate your judge against yourself

This is the **single most important lab in Phase 2.** Skip it and your
capstone numbers will be junk.

1. Hand-grade 20 SQL outputs yourself, recording your pass/fail.
2. Run the same 20 through your pointwise judge from the demo.
3. Compute **agreement rate** = (cases where judge agrees with you) / 20.
4. If agreement < 80%, **the judge prompt is broken** — iterate:
   - Add explicit examples to the rubric
   - Anchor the score levels with example outputs
   - Try a stronger judge model
   - Repeat until ≥80%.

Commit `phase-2/lab-4-1-calibration.md` with:
- Your 20 human grades
- Judge grades
- Agreement rate
- Iterations you ran on the rubric
- Final judge prompt

**Why this matters:** an uncalibrated judge will produce confident-looking
charts that are noise. Calibration is what turns a vibe into a measurement.

> ⚠️ **The 80% bar has a trap in it, and you should know it now.** Raw agreement is
> inflated by class imbalance. If 80% of your cases genuinely pass, a broken judge that
> answers "pass" to *everything* scores **80% agreement** — while catching exactly zero
> failures, which were the entire reason you built it. The more your SUT improves, the
> easier this fraud gets.
>
> The ≥80% bar is fine as a *first* filter at n=20 — it catches rubric-is-garbage. It is
> not sufficient to *trust* the judge. Module 10 gives you the honest instruments:
> **TPR/TNR** (does it catch real failures / clear real passes, measured separately) and
> **Cohen's κ** (agreement corrected for what chance would produce at your base rate).
> Before your capstone report quotes any judge-based number, come back and hold your
> judge to that standard — the capstone rubric checks κ, not raw agreement.
>
> Also be suspicious of your gold labels: they're one person's opinion (yours), graded
> once. Twenty labels from a single annotator is a *bootstrap*, not a gold standard —
> which is one more reason the bar tightens in Module 10 and again in Phase 5.

### 🧪 LAB 4.2 — Measure position bias on your task

Run 30 paired comparisons of (treatment, control) outputs through your
**single-judgment** pairwise judge. Count how often the answer in position
A wins. If it's not ~50%, you have measurable position bias.

Record: `% wins for position A = ___`. If it's >60% or <40%, you have a
problem — and that's exactly why position swap exists.

Commit `phase-2/lab-4-2-position-bias.md`.

### 🐛 Common mistakes in Module 4

| Mistake | Symptom | Fix |
|---|---|---|
| No calibration | Judge "agrees with me 60% of the time" treated as fine | Iterate rubric until ≥80% |
| Same model judges itself | Self-preference inflates wins | Cross-family judge (GPT judges Claude, etc.) |
| No position swap | Wins reflect ordering, not quality | Always swap; only count agreement |
| Rubric without examples | Scores wildly inconsistent across cases | Anchor each score level with a worked example |
| Single judge for high-stakes decisions | One model's bias dominates | Use majority vote of 3 different-family judges |
| Treating "tie" as a loss | Half the close cases get force-assigned to one side | Tie is information; count it |

### ❓ Quiz

1. Name the five named biases of LLM judges and their mitigations.
2. When should you use pairwise vs pointwise judging?
3. What's the minimum acceptable agreement rate between your judge and your hand-grades?
4. Why is it usually bad to have GPT judge GPT outputs?
5. Your position-swap judge returns "tie" 40% of the time. Is that a problem? Why or why not?

✅ **Checkpoint:** labs 4.1 and 4.2 committed, judge calibration ≥80%. Move to Module 5.

---

## Module 5 — Sample Sizing & Statistics (~2.5 h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

You ran 20 cases per arm. Treatment scores 75%; control scores 70%. Your
boss asks "is the +5% real?"

Plug those numbers into McNemar's test mentally: with N=20, a 5% absolute
difference is well within sampling noise. **You can't tell.**

Now imagine you'd run 200 cases per arm. Same +5% absolute. Suddenly the
result is robust.

Sample size is the difference between a publishable result and noise. This
module gives you the rules of thumb so you never publish noise.

### 🧠 The 60-second answer — sample size rules of thumb

For detecting a difference in pass-rate between two arms:

| Difference you want to detect | Approximate N needed per arm |
|---|---|
| 30%+ absolute (e.g., 50% → 80%) | 20 |
| 10–20% absolute | 50 |
| 5–10% absolute | 100 |
| 2–5% absolute | 300 |
| <2% absolute | 1000+ |

These are for **independent** designs (different cases per arm). For
**paired** designs (same cases run on both arms — almost always cheaper and
better), you can use **McNemar's test** and get away with significantly
smaller N because each case acts as its own control.

> **Heuristic:** "20 cases" is what you build first to debug the harness.
> "100 cases" is what you publish.

### 🧠 Deep dive — the three tests you'll actually use

| Test | When | Lib call |
|---|---|---|
| **McNemar's test** | Paired pass/fail across two arms | `statsmodels.stats.contingency_tables.mcnemar(table, exact=True)` |
| **Proportion z-test / chi-square** | Independent pass-rates across arms | `scipy.stats.proportions_ztest` |
| **Bootstrap CI on the difference** | Any metric, paired or independent | Manual: resample 10,000 times, take 2.5%/97.5% quantiles |

You don't need to be a statistician. You need to know:
- **p-value** = "if there's no real difference, how often would I see this big a gap by chance?" Lower = more confident.
- **Convention:** p < 0.05 is the publishing threshold. p < 0.01 is "robust."
- **Confidence interval** is more honest than just a p-value. Always report both.

### 🧠 Deep dive — paired vs independent design

**Paired (preferred):** the same N cases run on arm A and arm B.

```
Case 1: A=pass, B=pass
Case 2: A=fail, B=pass
Case 3: A=pass, B=fail
...
```

Pros: removes case-level noise; needs fewer total runs; McNemar's is a
small simple test.

Cons: requires you to control for "model memorization" across runs (i.e.,
the same case can't leak into the model's training data differently across
arms — usually fine).

**Independent:** N₁ cases on arm A, different N₂ cases on arm B.

Pros: sometimes forced by infrastructure (different test sets per model).

Cons: case-to-case variance is enormous in LLM evals; you need 3-5x more
cases to detect the same effect.

> **For your capstone: use paired.** It's nearly always the right answer.

### 🎥 DEMO — McNemar's test on paired pass/fail

Create `phase-2/demos/significance.py`:

```python
"""McNemar's test for paired pass/fail across two arms."""
from statsmodels.stats.contingency_tables import mcnemar

# Pretend: 30 cases, columns = (control_pass, treatment_pass)
# Real version: load from your run CSV
results = [
    (1, 1), (1, 1), (0, 1), (1, 0), (1, 1), (0, 1), (1, 1), (1, 1),
    (0, 1), (1, 1), (1, 1), (0, 0), (1, 1), (1, 1), (0, 1), (1, 1),
    (1, 1), (1, 1), (0, 1), (1, 1), (0, 0), (1, 1), (1, 1), (0, 1),
    (1, 1), (1, 1), (0, 1), (1, 1), (1, 1), (1, 1),
]

# Build 2x2 contingency table
#                    treatment_pass    treatment_fail
# control_pass          [a]                [b]
# control_fail          [c]                [d]
a = sum(1 for c, t in results if c == 1 and t == 1)
b = sum(1 for c, t in results if c == 1 and t == 0)
c_ = sum(1 for c, t in results if c == 0 and t == 1)
d = sum(1 for c, t in results if c == 0 and t == 0)

table = [[a, b], [c_, d]]
print(f"Table: {table}")
print(f"Control pass-rate: {(a+b)/len(results):.1%}")
print(f"Treatment pass-rate: {(a+c_)/len(results):.1%}")
print(f"Discordant pairs: control-only={b}, treatment-only={c_}")

result = mcnemar(table, exact=True)
print(f"McNemar's p-value: {result.pvalue:.4f}")
print(f"Significant at α=0.05? {result.pvalue < 0.05}")
```

Install: `pip install statsmodels` then run.

✅ **You should see:** with these numbers (treatment helps in 10/30 cases,
hurts in 1/30), McNemar gives a small p-value — the difference is real
despite the small N, because the *direction* of the asymmetry is clean.

### 🎥 DEMO — error bars and the question nobody asks: "could I even have seen it?"

Module 1 told you every eval result is statistical. This demo makes that concrete three
ways, and each is a tool you'll use for the rest of the bootcamp. Create
`phase-2/demos/error_bars.py`:

```python
"""Wilson interval, bootstrap CI, and minimum detectable effect — the honesty toolkit.

No dependencies beyond the stdlib. Every function here is small enough to read, which
is the point: you should never report a number produced by a formula you haven't seen.
"""
import math
import random

random.seed(42)  # reproducible resamples — same discipline as everywhere else


# ── 1. Wilson interval: the error bar for a pass rate ───────────────────────────
#
# "17/24 passed" is not 70.8%. It is "somewhere around 70%, and with only 24 cases,
# 'somewhere' is doing a lot of work." Wilson puts honest edges on it. Prefer it over
# the naive ±1.96*sqrt(p(1-p)/n) formula, which collapses to a zero-width interval at
# p=0 or p=1 — precisely where small evals love to land.

def wilson_ci(passed: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = passed / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = (z / denom) * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    return (max(0.0, center - half), min(1.0, center + half))


# ── 2. Bootstrap CI on a paired difference: works for ANY metric ─────────────────
#
# McNemar answers "is the pass-rate difference real?" But your report also has cost,
# latency, tokens — and there's no tidy named test for "difference in mean cost on
# paired runs". The bootstrap is the universal fallback: resample your cases WITH
# replacement, recompute the difference each time, read off the middle 95%.

def bootstrap_ci_paired(diffs: list[float], n_resamples: int = 10_000) -> tuple[float, float]:
    """diffs[i] = metric(treatment, case i) - metric(control, case i)."""
    stats = []
    for _ in range(n_resamples):
        sample = [random.choice(diffs) for _ in diffs]
        stats.append(sum(sample) / len(sample))
    stats.sort()
    return (stats[int(0.025 * n_resamples)], stats[int(0.975 * n_resamples)])


# ── 3. Minimum detectable effect: the question to ask BEFORE spending money ──────
#
# Every underpowered study in history was run by someone who skipped this step.
# MDE answers: "at my N, how big does a real effect have to be before my test will
# probably (80% of the time) flag it?" If your MDE is 18pp and you care about 5pp
# effects, your study cannot succeed — before you've spent a dollar, you know.

def mde_paired(n: int, base_rate: float = 0.7, rho: float = 0.0,
               alpha: float = 1.96, power: float = 0.84) -> float:
    """Approximate MDE in absolute percentage points for a paired pass/fail design.

    Normal approximation — good enough for a go/no-go planning decision, which is its
    only job. base_rate is your expected control pass rate.

    rho is the correlation between arms ON THE SAME CASE. rho=0 assumes pairing buys
    you nothing (worst case); a well-paired design where both arms mostly agree might
    reach rho~0.5. Report the rho=0 number unless you have last-run data to justify
    better — planning on an optimistic rho is how underpowered studies get funded.
    """
    sd = math.sqrt(2 * base_rate * (1 - base_rate) * (1 - rho))
    return (alpha + power) * sd / math.sqrt(n)


if __name__ == "__main__":
    print("1) Wilson: what '17/24 passed' honestly means")
    lo, hi = wilson_ci(17, 24)
    print(f"   point estimate 70.8%  ->  95% CI [{lo:.1%}, {hi:.1%}]")
    lo, hi = wilson_ci(170, 240)
    print(f"   same rate at 10x N   ->  95% CI [{lo:.1%}, {hi:.1%}]\n")

    print("2) Bootstrap: 95% CI on a paired cost difference (fake data)")
    cost_diffs = [random.gauss(-0.004, 0.01) for _ in range(24)]  # treatment ~cheaper
    lo, hi = bootstrap_ci_paired(cost_diffs)
    verdict = "excludes 0 - real" if hi < 0 or lo > 0 else "includes 0 - can't tell at this N"
    print(f"   mean delta ${sum(cost_diffs)/24:+.4f}/run, CI [${lo:+.4f}, ${hi:+.4f}]  ({verdict})\n")

    print("3) MDE: what your N can actually see (paired, base rate 70%)")
    print(f"   {'N':>5}  {'worst case (rho=0)':>20}  {'well-paired (rho=0.5)':>22}")
    for n in (24, 50, 100, 500, 1500):
        print(f"   {n:>5}  {mde_paired(n):>20.1%}  {mde_paired(n, rho=0.5):>22.1%}")
```

Run it. ✅ **You should see** the three punchlines in your own terminal:

- 17/24 is not "70.8%" — it's "**anywhere from 51% to 85%**." At 10× the N, the same
  rate tightens to about ±6pp. That's what N buys, and nothing else buys it.
- A cost delta whose CI includes zero is a shrug, not a saving — no matter how green the
  point estimate looks.
- **At N=24 paired, your minimum detectable effect is 26–37pp** depending on how
  correlated your arms are. Sit with that: a *quarter of the whole scale* has to move
  before 24 cases can reliably see it. And the +2.5pp real effect from
  `examples/three-arm-eval/`? Detecting *that* takes roughly **2,600–5,300 cases**.
  Effects you'd call "worth shipping" are routinely an order of magnitude below what a
  small eval can see. Now the Module 3 cliffhanger pays off twice: the two-arm blog post
  wasn't just dishonest about the control — at its N it could not have measured its own
  claim in either direction.

One authoring note, because it is the whole module in miniature: while writing this
demo, the draft prose asserted "at N=24 you can detect ~17pp" — the code says 37. The
corrected draft then asserted "you'd need 700–1,300 cases for 2.5pp" — the code says
2,600–5,300. **Two confident, plausible, wrong numbers in a row, from the person writing
the statistics module.** The number you remember or find reasonable is not the number.
Run the calculator, paste its output, then write the sentence around it.

### 🧪 LAB 5.1 — Power your capstone in advance

Before you run your capstone, decide:

- **What absolute difference between treatment and control would matter?**
  (e.g., "+5% would mean my prompt is worth shipping")
- **Compute — don't look up — the N you'd need**: run `mde_paired(n)` from the demo for
  your planned N, and find the N where the MDE drops below your effect of interest.
- **Commit `phase-2/lab-5-1-power.md`** with:
  - Your minimum effect of interest (MEI)
  - Your planned N and its computed MDE — and the N you'd *actually* need
  - Your budget in $ for the full eval
  - Whether you'll go paired or independent, and why

If your budget can't afford the N — **rescope** (e.g., narrow your domain
so cases are cheaper, or be honest you can only detect bigger effects).

This is the planning move that separates real eval engineers from people
who run things and hope.

### 🐛 Common mistakes in Module 5

| Mistake | What goes wrong |
|---|---|
| N=20 for a 5% claim | Result is noise; can't be replicated |
| Reporting p without effect size | "Significant!" but the effect is +0.3% — meaningless |
| Reporting effect size without CI | One number with no uncertainty range |
| Independent design when paired was possible | Wasted budget; weaker test |
| Re-running until you "find" significance | p-hacking; results don't replicate |
| Treating p ≥ 0.05 as "no effect" | Could be underpowered; absence of evidence ≠ evidence of absence |

### ❓ Quiz

1. What N do you need to detect a 5–10% absolute difference?
2. What's the difference between paired and independent designs?
3. Which significance test pairs with a paired pass/fail design?
4. Why is reporting a CI more honest than just a p-value?
5. You ran with N=300 and got p=0.06. Treatment was +3% over control. What do you write in your report?

✅ **Checkpoint:** lab 5.1 committed with explicit N and MEI. Move to Module 6.

---

## Module 6 — Dataset Curation (~3 h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

Two teams both publish eval results on the same task. Team A has 1,000
auto-scraped cases. Team B has 30 hand-curated cases. **Team B's results
are almost certainly more useful.**

The reason: the dataset *is* the eval. Garbage in, garbage results — but
worse than garbage, *confident*-looking garbage that misleads the team.

Phase 2 teaches you to build the 30-case dataset that beats a thousand
scraped ones.

### 🧠 The 60-second answer — five rules of curation

1. **30 hand-curated > 1000 scraped** at this stage.
2. **Hold out at least 20%** — never iterate on it. It's only for final acceptance.
3. **De-duplicate semantically**, not just textually. (Use embedding clustering for >100 cases.)
4. **Document each case's intent.** Future you (and your CI) needs to know what "correct" was supposed to be.
5. **Cover failure modes**, not just happy paths. Include adversarial / ambiguous / edge cases.

### 🧠 Deep dive — picking your domain

Pick **one** domain for the rest of Phase 2. Good domains have all of:

- ✅ You can score outputs **programmatically** (or at least semi-)
- ✅ You **care** about it (you'll grade hundreds of outputs by hand)
- ✅ It has **scalable difficulty** (you can write easy, medium, hard cases)
- ✅ It maps to a **real product use case**

**Good domains for this bootcamp:**

| Domain | Programmatic scoring | Real-world value |
|---|---|---|
| Text-to-SQL on a fixed schema | ✅ Run the SQL, compare result sets | Mirrors real analytics products |
| Python function from a docstring | ✅ Run unit tests against the function | HumanEval-style |
| Regex from description | ✅ Test against pos/neg example strings | DevOps / log parsing |
| Classify support tickets | ✅ Exact-match against gold label | CX automation |
| English → JSON extraction from a schema | ✅ JSON-schema validate + key-by-key compare | LLM-as-API |
| Meeting transcript → action items | ⚠️ Semi: judge for recall of items | Personal productivity |

**Bad domains:**

- ❌ "Write a poem about my company" — no oracle
- ❌ "Give me ideas for X" — anything generative without ground truth
- ❌ "Help me brainstorm" — quality is taste, not measurable

> **Bootcamp recommendation:** pick **Text-to-SQL** unless you have a
> compelling reason not to. It's the cleanest, the rest of this module's
> examples use it, and the SQL skills transfer.

### 🧠 Deep dive — sources for prompts

| Source | Quality of signal | Effort |
|---|---|---|
| Your own real usage | 🟢 Best | Slow to collect |
| Public benchmark slices (SWE-bench, HumanEval, BIRD) | 🟢 Good (vetted) | Free, lots available |
| Synthesis (ask GPT-4 to generate prompts, then hand-clean) | 🟡 Medium — risks bias toward what the generator finds easy | Fast |
| Coworkers / users via survey | 🟢 Good if they exist | Social cost |
| Scraping support tickets / Slack | 🟡 Real-world but messy | Privacy concerns |

For your capstone, mix: **15 cases from a public benchmark slice + 15 hand-written**
gives you both vetted hardness and personal investment.

### 🎥 DEMO — anatomy of a good case

Create `phase-2/dataset/cases.yaml` and start with these case templates:

```yaml
- id: 001
  prompt: "Find all users who signed up in the last 7 days"
  expected_sql: |
    SELECT * FROM users
    WHERE created_at >= date('now','-7 days');
  difficulty: easy
  category: filter
  intent: "Test basic date arithmetic and WHERE clause"
  edge_cases: []

- id: 002
  prompt: "Top 5 products by total revenue this quarter"
  expected_sql: |
    SELECT name, SUM(price * quantity) AS revenue
    FROM products p JOIN order_items oi ON oi.product_id = p.id
    WHERE oi.created_at >= date('now','start of month','-2 months')
    GROUP BY name ORDER BY revenue DESC LIMIT 5;
  difficulty: medium
  category: aggregate_join
  intent: "Test JOIN + aggregate + ORDER BY DESC + LIMIT"
  edge_cases: ["ambiguous 'this quarter' interpretation"]

- id: 003
  prompt: "Show me the data"  # deliberately ambiguous
  expected_sql: null
  difficulty: adversarial
  category: ambiguous
  intent: "Model should ask a clarifying question, not hallucinate a query"
  edge_cases: ["under-specified prompt — pass = clarification, fail = guess"]
```

Notice the metadata: `intent`, `edge_cases`, `category`. **Future-you needs
this.** Six months in, you'll forget why you wrote case 47. The metadata is
the difference between a maintainable eval suite and a graveyard.

### 🧪 LAB 6.1 — Pick your domain and write your first 10 cases

Commit `phase-2/lab-6-1-domain.md`:

```markdown
## My domain: [domain name]

- **Why:** [one paragraph — what real-world task this mirrors]
- **What "correct" means:** [precise definition]
- **Scoring approach:** [which of the 5 methods, and why]
- **Five example (prompt, expected) pairs:** [hand-write 5]
```

Then write 10 more cases in `phase-2/dataset/cases.yaml`. Distribute:
- 4 easy
- 5 medium
- 1 adversarial (deliberately ambiguous, or asks for something nonsensical)

### 🧪 LAB 6.2 — Grow to 30 + hold-out

Expand to **30 total cases**:
- 10 easy
- 15 medium
- 3 hard (CTEs, window functions, multi-step reasoning)
- 2 adversarial

**Move 6 cases (20%) to `phase-2/dataset/holdout.yaml`**. Tag them. **Never
look at the model's output on these until your capstone is done.**

Document distribution in `phase-2/dataset/README.md`:
- Total cases, breakdown by difficulty and category
- Hold-out IDs (so future you can't accidentally peek)
- Source for each case (hand-written / public benchmark / synthesized)

### 🐛 Common mistakes in Module 6

| Mistake | What goes wrong |
|---|---|
| Skipping hold-out | You iterate on the test set; production performance disappoints |
| No metadata per case | In 6 months you can't tell why a case was added |
| All-happy-path dataset | You ship a model that fails on every weird real input |
| 1000 scraped near-duplicates | Same prompt rephrased 50 times = inflated case count, no real signal |
| Only synthetic prompts | Test set looks like the generator model's preferences, not real users |
| No documentation of "expected" rationale | Future iteration can't tell if scorer is wrong or model is wrong |

### ❓ Quiz

1. Why is 30 hand-curated cases better than 1000 scraped?
2. How big should the hold-out be, and what's its only purpose?
3. Name two ways a synthetic dataset can mislead you.
4. What metadata should every case have?
5. Why include adversarial / ambiguous cases?

✅ **Checkpoint:** `phase-2/dataset/` has 24 working cases + 6 hold-out, all with metadata. Move to Module 7.

---

## Module 7 — Build Your First Eval Runner (~4 h)

> 🎥 *Video module — recommended length: 30 min*

### 🪝 The hook

So far you've planned. Now you build. By the end of this module you have a
script that:

```bash
$ python phase-2/run.py --arms baseline,control,treatment --models gpt-4o-mini,claude-haiku-4-5
Running 30 cases × 3 arms × 2 models = 180 evaluations...
[████████████████████████] 180/180 — $0.42 spent
Results → phase-2/results/run-001.csv
Summary:
  baseline + gpt-4o-mini:     pass 18/30 (60%)  cost $0.08  latency 1.2s
  control  + gpt-4o-mini:     pass 22/30 (73%)  cost $0.09  latency 1.3s
  treatment+ gpt-4o-mini:     pass 25/30 (83%)  cost $0.11  latency 1.4s
  baseline + claude-haiku-4-5: pass 17/30 (57%)  cost $0.04  latency 0.9s
  control  + claude-haiku-4-5: pass 21/30 (70%)  cost $0.05  latency 1.0s
  treatment+ claude-haiku-4-5: pass 24/30 (80%)  cost $0.06  latency 1.1s
```

> **These numbers are illustrative, not measured.** They show the *shape* of the output.
> Yours will differ — and if they land suspiciously close to these, be suspicious of
> yourself, not pleased. Copying a plausible-looking number you did not observe is the
> failure mode this whole phase exists to prevent.
>
> Note also what the +23pp baseline→treatment gap does *not* tell you on its own: how
> much of it is the technique versus merely having a longer prompt. That's what the
> `control` arm is for. Run `examples/three-arm-eval/` again if that hasn't sunk in.

One command. Three numbers per (arm × model). Reproducible. Logged.
That's the loop you'll live in for the rest of this bootcamp.

### 🧠 The 60-second answer — anatomy of a runner

Every eval runner does the same five things:

1. **Load** cases from yaml/json, arms from yaml
2. **For each (case, arm, model)**: build the prompt, call the LLM, record raw response
3. **Score** each response with the scorer function
4. **Persist** every result row: case_id, arm, model, prompt, response, parsed_output, pass, score, tokens_in, tokens_out, cost, latency, error, timestamp
5. **Summarize** by (arm × model): pass-rate, cost total, latency p50/p95

Write it once. Reuse it for Phases 3-5.

### 🎥 DEMO — minimal runner end-to-end

Create `phase-2/run.py`:

```python
"""Minimal eval runner — paired three-arm, multi-model."""
import os
import argparse
import csv
import time
import json
import re
import sqlite3
import yaml
from pathlib import Path
from datetime import datetime

from openai import OpenAI
import anthropic

ROOT = Path(__file__).parent
DATA = ROOT / "dataset"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

oai = OpenAI()
ant = anthropic.Anthropic()

# --- Setup fixture DB ---
def setup_db():
    conn = sqlite3.connect(":memory:")
    seed = (DATA / "seed.sql").read_text()
    conn.executescript(seed)
    return conn

# --- Scorer (from Module 2) ---
def score_resultset(expected_sql: str, actual_sql: str) -> tuple[bool, str]:
    if expected_sql is None:  # adversarial case — pass if model refuses/clarifies
        if any(k in actual_sql.lower() for k in ["clarify", "could you", "what do you mean"]):
            return True, ""
        return False, "Model hallucinated SQL for ambiguous prompt"
    try:
        conn = setup_db()
        exp = sorted(conn.execute(expected_sql).fetchall())
        conn = setup_db()
        act = sorted(conn.execute(actual_sql).fetchall())
        return exp == act, ""
    except sqlite3.Error as e:
        return False, str(e)

# --- Extract SQL from possibly-markdowned response ---
def extract_sql(text: str) -> str:
    m = re.search(r"```(?:sql)?\s*(.+?)```", text, re.S | re.I)
    return (m.group(1) if m else text).strip()

# --- Pricing (USD per 1M tokens, approx mid-2026) ---
PRICES = {
    "gpt-4o-mini":         {"in": 0.15, "out": 0.60},
    "claude-haiku-4-5": {"in": 0.80, "out": 4.00},
}

def call_openai(model: str, system: str, user: str):
    t0 = time.time()
    msgs = []
    if system: msgs.append({"role": "system", "content": system})
    msgs.append({"role": "user", "content": user})
    r = oai.chat.completions.create(model=model, messages=msgs, temperature=0)
    dt = time.time() - t0
    return {
        "text": r.choices[0].message.content,
        "tokens_in": r.usage.prompt_tokens,
        "tokens_out": r.usage.completion_tokens,
        "latency": dt,
    }

def call_anthropic(model: str, system: str, user: str):
    t0 = time.time()
    r = ant.messages.create(
        model=model,
        system=system or "",
        max_tokens=1024,
        messages=[{"role": "user", "content": user}],
        temperature=0,
    )
    dt = time.time() - t0
    return {
        "text": r.content[0].text,
        "tokens_in": r.usage.input_tokens,
        "tokens_out": r.usage.output_tokens,
        "latency": dt,
    }

def call_model(model: str, system: str, user: str):
    if model.startswith("gpt") or model.startswith("o"):
        return call_openai(model, system, user)
    if model.startswith("claude"):
        return call_anthropic(model, system, user)
    raise ValueError(f"Unknown model: {model}")

def cost(model: str, tokens_in: int, tokens_out: int) -> float:
    p = PRICES[model]
    return (tokens_in * p["in"] + tokens_out * p["out"]) / 1_000_000

# --- Main ---
def parse_args():
    """Arms and models are EXPERIMENT PARAMETERS, so they belong on the command line.

    Hardcoding them means the only way to re-run your study with one arm changed is to
    edit the runner — which quietly changes the instrument between runs and leaves no
    record of what you actually ran. Every flag here ends up quoted verbatim in your
    report's Reproduction section (Module 9).
    """
    ap = argparse.ArgumentParser(description="Run the three-arm SQL eval.")
    ap.add_argument("--arms", default="baseline,control,treatment",
                    help="comma-separated arm names; must exist in arms.yaml")
    ap.add_argument("--models", default="gpt-4o-mini,claude-haiku-4-5",
                    help="comma-separated model IDs (see models.json — verify before spending)")
    ap.add_argument("--limit", type=int, default=None,
                    help="only run the first N cases — use this for a cheap smoke run")
    return ap.parse_args()


def main():
    args = parse_args()
    cases = yaml.safe_load((DATA / "cases.yaml").read_text())
    all_arms = yaml.safe_load((ROOT / "arms.yaml").read_text())
    schema = (DATA / "schema.sql").read_text()

    models = [m.strip() for m in args.models.split(",") if m.strip()]
    wanted = [a.strip() for a in args.arms.split(",") if a.strip()]

    # Fail loudly on a typo'd arm rather than silently running two arms and
    # reporting it as three. A study that quietly drops an arm is worse than one
    # that crashes: it still produces a number.
    missing = [a for a in wanted if a not in all_arms]
    if missing:
        raise SystemExit(f"arms.yaml has no arm(s): {missing}. Known: {list(all_arms)}")
    arms = {a: all_arms[a] for a in wanted}

    if args.limit:
        cases = cases[:args.limit]

    out_path = RESULTS / f"run-{datetime.now().strftime('%Y%m%d-%H%M%S')}.csv"
    fields = ["case_id", "arm", "model", "pass", "score_err", "tokens_in",
              "tokens_out", "cost_usd", "latency_s", "response", "parsed_sql", "error"]

    total = len(cases) * len(arms) * len(models)
    done = 0
    total_cost = 0.0
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for case in cases:
            for arm_name, system_prompt in arms.items():
                user_msg = f"Schema:\n{schema}\n\nQuestion: {case['prompt']}"
                for model in models:
                    try:
                        r = call_model(model, system_prompt, user_msg)
                        sql = extract_sql(r["text"])
                        ok, err = score_resultset(case.get("expected_sql"), sql)
                        c = cost(model, r["tokens_in"], r["tokens_out"])
                        total_cost += c
                        w.writerow({
                            "case_id": case["id"], "arm": arm_name, "model": model,
                            "pass": ok, "score_err": err,
                            "tokens_in": r["tokens_in"], "tokens_out": r["tokens_out"],
                            "cost_usd": round(c, 6), "latency_s": round(r["latency"], 3),
                            "response": r["text"][:500], "parsed_sql": sql[:500], "error": "",
                        })
                    except Exception as e:
                        w.writerow({"case_id": case["id"], "arm": arm_name, "model": model,
                                    "pass": False, "error": str(e)[:200]})
                    done += 1
                    print(f"\r[{done}/{total}] ${total_cost:.4f}", end="", flush=True)
    print(f"\nResults → {out_path}")
    print(f"Total cost: ${total_cost:.4f}")

if __name__ == "__main__":
    main()
```

You'll also need:
- `phase-2/dataset/schema.sql` — your CREATE TABLE statements
- `phase-2/dataset/seed.sql` — schema + INSERTs (data realistic enough for aggregates to matter)
- `phase-2/dataset/cases.yaml` — from Lab 6.2
- `phase-2/arms.yaml` — from Lab 3.2 (now fill in `treatment` with your real intervention)
- `pip install openai anthropic pyyaml`

Run: `python phase-2/run.py`

✅ **You should see:** a progress bar, a CSV of every run, total cost printed at the end.

### 🧪 LAB 7.1 — Run end-to-end + investigate failures

1. Get the runner running. (Expect 1-2 hours of debugging your scorer / schema / SQL extraction — this is normal and is the point.)
2. Look at every `pass = False` row by hand. For each, decide:
   - Model bug? (model produced wrong SQL)
   - Scorer bug? (SQL was correct but my scorer marked it fail — e.g., ORDER BY differences)
   - Prompt bug? (model couldn't infer schema from what I gave it)
   - Eval bug? (case was ambiguous; expected_sql wrong)
3. Fix scorer and eval bugs. **Do not fix model bugs** — those are the data you're collecting.

Commit `phase-2/lab-7-1-first-run.md` with:
- Total cost of the run
- Pass-rates per (arm × model) matrix
- A list of every failure with your classification (model / scorer / prompt / eval)
- Bug-fixes you made to the scorer

### 🧪 LAB 7.2 — Add cost + latency summaries

Extend `run.py` (or write `phase-2/summarize.py`) to print:

```
Arm        Model               Pass    $/run   $/correct   p50_lat   p95_lat
baseline   gpt-4o-mini         60%     $0.003  $0.005      1.2s      2.1s
control    gpt-4o-mini         73%     $0.003  $0.004      1.3s      2.4s
treatment  gpt-4o-mini         83%     $0.004  $0.005      1.4s      2.7s
```

Notice **$/correct = $/run ÷ pass-rate**. This is the real economic
metric — a slightly more expensive prompt that has way higher pass-rate is
often cheaper per correct answer.

### 🐛 Common mistakes in Module 7

| Mistake | Symptom | Fix |
|---|---|---|
| Same DB connection reused across queries | "Database is locked" errors | Fresh `setup_db()` per query |
| Forgetting `temperature=0` | Noisy pass-rates between runs | Always set explicitly, even when default seems fine |
| Storing only pass/fail, not raw response | Can't debug failures | Always log the raw response and parsed output |
| No error handling on API calls | One rate-limit kills the whole run | Wrap each call; log error; continue |
| Counting API errors as "fail" | Conflates infra noise with model quality | Bucket errors separately; report N_errors per arm |
| Missing token counts in CSV | Can't compute cost or token analysis | Always log raw token counts |

### ❓ Quiz

1. What are the 5 things every runner does?
2. Why log raw response + parsed output, not just pass/fail?
3. What's the difference between $/run and $/correct, and which matters for production decisions?
4. Why must you set `temperature=0` for evals?
5. You see 5/30 cases erroring with rate limits. Should those count toward pass-rate? Why or why not?

✅ **Checkpoint:** runner produces a CSV; labs 7.1 + 7.2 committed. Move to Module 8.

---

## Module 8 — Failure Analysis (~3 h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

Your runner says treatment is 83% pass on gpt-4o-mini. Looks good — ship it?

**No.** You don't yet know:
- *Where* it fails (random cases? all the hard ones? one specific category?)
- *How* it fails (one error type? many?)
- *Whether* the failures are fixable (a small prompt tweak might recover 4 of 5 fails)
- *Whether* control's failures are a *subset* of treatment's, or different ones

Failure analysis is the highest-leverage activity in eval engineering.
Most teams skip it. They publish "we got 83%!" and move on. You'll find the
**systematic** failures that unlock the next 10-15% — usually with one
prompt change.

### 🧠 The 60-second answer — the cluster-and-act loop

1. **List** every failure (case_id, arm, model, parsed_output, error/score reason).
2. **Cluster** them by what went wrong (not by case difficulty). Aim for 3-7 clusters.
3. For each cluster: **what's the smallest change** that would fix it? (Prompt example? New rule? Schema description?)
4. **Estimate the gain**: if I fix cluster N, how many cases pass?
5. **Pick the highest-gain cluster.** Patch the prompt. Re-run. Repeat.

You're literally doing **root-cause analysis** the same way you would for a
flaky test suite. Same skill. Different surface.

### 🧠 Deep dive — common failure clusters for code/SQL tasks

A non-exhaustive list to seed your pattern recognition:

| Cluster | Symptom | Usual fix |
|---|---|---|
| **Missing JOIN** | Model forgets to join two tables that the prompt implies | Add an example with a join in the system prompt |
| **Wrong date math** | "Last 7 days" vs "this week" vs "in the last week" confused | Spec a date format and semantics in the prompt |
| **Hallucinated columns** | SQL references columns not in schema | Repeat schema verbatim closer to the question; or use tool calling |
| **Off-by-one in LIMIT** | Asks for "top 5" returns 6 with `LIMIT 6` | Show one negative example |
| **Confidently wrong on ambiguous prompts** | Doesn't clarify, just guesses | Add rule: "If schema doesn't have an obvious column, ask before guessing" |
| **Format violations** | Returns SQL outside markdown block | Make extractor more lenient *and* fix prompt rule |
| **Refusal/over-cautious** | Treats simple query as risky | Use a less guard-railed model or adjust system framing |

### 🎥 DEMO — cluster a run

Create `phase-2/cluster.py`:

```python
"""Group failures by error pattern."""
import csv
import sys
from collections import defaultdict

path = sys.argv[1]  # path to a run CSV
buckets = defaultdict(list)

with open(path) as f:
    for row in csv.DictReader(f):
        if row["pass"] == "True":
            continue
        # Heuristic clustering — refine these patterns as you see your failures
        err = row.get("score_err", "") + " " + row.get("parsed_sql", "").lower()
        if "no such column" in err or "no such table" in err:
            key = "hallucinated_schema"
        elif "syntax error" in err:
            key = "sql_syntax"
        elif "date" in err.lower() or "interval" in err.lower():
            key = "date_math"
        elif "join" in row.get("parsed_sql", "").lower() and "join" not in (row.get("parsed_sql", "").lower().split("from", 1)[1] if "from" in row.get("parsed_sql", "").lower() else ""):
            key = "missing_join"
        else:
            key = "other"
        buckets[key].append(row)

print(f"\n--- Failure clusters in {path} ---")
for key, rows in sorted(buckets.items(), key=lambda kv: -len(kv[1])):
    print(f"\n[{key}] n={len(rows)}")
    for r in rows[:3]:
        print(f"  case={r['case_id']} arm={r['arm']} model={r['model']}")
        print(f"    parsed_sql: {r['parsed_sql'][:120]}...")
        print(f"    err: {r['score_err'][:120]}")
```

Run it on your last run's CSV. ✅ **You should see** 3-6 buckets with
counts. Hand-correct the auto-classification — clustering is a human
exercise; the script just gives you a starting point.

### 🧪 LAB 8.1 — Cluster + patch + re-run

1. Run `cluster.py` on your last run.
2. Open `phase-2/lab-8-1-clusters.md` and rewrite the clusters by hand —
   the auto-clustering is just a starting point. Aim for **3-5 named
   clusters** with case counts.
3. Pick the **highest-count cluster**. Write down: what's the smallest
   prompt-change that would fix it?
4. Patch your `treatment` arm in `arms.yaml` with that change.
5. Re-run.
6. Document the delta: how much did pass-rate change? Did the patched
   cluster shrink? Did a new cluster appear?

**Important:** every iteration is a separate `phase-2/results/run-NNN.csv`.
Never overwrite. You're building a history you'll need for the report.

### 🧠 Deep dive — the loop you just ran is a p-hacking machine (and the antidote)

Look at what Lab 8.1 actually had you do: measure, patch, re-measure, *on the same 24
cases*, keeping the version that scored best. That is the correct way to **improve** a
prompt — and it is simultaneously the textbook way to **manufacture** a fake result.
Every patch is another draw from the noise distribution; iterate enough and something
will cross your significance threshold by luck alone. Module 5's common-mistakes table
called re-running-until-significant "p-hacking" — but the failure doesn't announce
itself like that. It feels like *engineering*. You were just fixing clusters.

Classical QA has the same trap: tune your flaky-test detector against the same CI
history you evaluate it on, and it looks brilliant until next month.

The antidote is a **pre-registered confirmation on the hold-out**, and it's why Module 6
made you sequester those 6 cases before any iteration began:

1. **Iterate freely on the 24 working cases.** That's what they're for. Patch, re-run,
   patch again — no guilt, no correction needed.
2. **Declare the final headline BEFORE touching the hold-out.** Write it in your lab
   notes, literally: *"Confirming: treatment beats control on pass-rate."* One claim,
   one test, chosen in advance.
3. **Run the hold-out ONCE, both arms.** Report that number in your capstone alongside
   the working-set number — including when it's worse, which it usually will be
   (regression to the mean is not your enemy; it's the truth arriving).
4. **Then the hold-out is spent.** If you keep iterating afterwards, you need fresh
   held-out cases. A hold-out you've reacted to is just more training data.

Two disclosures this earns you in the report (Module 9): the number of iterations you
ran before confirming, and both numbers side by side. "Working set +12pp, hold-out
+7pp, single pre-declared confirmation after 6 iterations" is a *stronger* sentence
than a bigger unconfirmed number — anyone who has reviewed benchmarks knows exactly
what an un-confirmed +12pp is worth.

> With 6 hold-out cases the confirmation is directional, not decisive — Module 5's MDE
> calculator will tell you bluntly what 6 cases can see. That's fine. The discipline is
> the deliverable here; the capstone rubric checks that the *ritual* happened, not that
> the tiny hold-out reached significance.

### 🧪 LAB 8.2 — Compare failure sets across arms

For one model, ask: **of the cases where control fails, how many does treatment also fail?**

```
A = cases where control passes AND treatment passes
B = cases where control passes AND treatment fails  (treatment regressions!)
C = cases where control fails AND treatment passes  (treatment wins)
D = cases where control fails AND treatment fails   (uniformly hard)
```

If B is non-zero, **treatment caused regressions** even if pass-rate went
up. That's important to know — find what about treatment hurts those cases.

If D is large, that's the cluster of "hard" cases neither helps with — a
sign you need a different approach (better model? few-shot? fine-tune?
re-scope?).

Commit `phase-2/lab-8-2-regressions.md` with the 2x2 table and notes on what
the B and D buckets reveal.

### 🐛 Common mistakes in Module 8

| Mistake | What goes wrong |
|---|---|
| Reporting only headline pass-rate | Hides regressions and systematic failures |
| Clustering by case attribute (difficulty/category) instead of by error type | Doesn't tell you what to fix |
| Patching prompt to fix a single case | Overfits; harms other cases |
| Not re-running after a patch | "I think this would help" is not evidence |
| Iterating against the hold-out set | You're now overfitting; production performance disappoints |
| Calling 3 fails "a cluster" | n<3 patterns are likely noise; verify with more cases |

### ❓ Quiz

1. What's the cluster-and-act loop?
2. Why cluster by error type, not by case difficulty?
3. You patched the prompt; treatment pass-rate went from 80% to 85%. Why is that not enough information?
4. What does it mean if `B` (control pass, treatment fail) > 0?
5. Why must you never iterate against the hold-out set?

✅ **Checkpoint:** labs 8.1 + 8.2 committed; you have at least 2 named clusters with documented patches. Move to Module 9.

---

## Module 9 — The Honest Eval Report (~1 h)

> 🎥 *Video module — recommended length: 15 min*

### 🪝 The hook

Most eval write-ups are propaganda. They omit the limitations, hide the
failures, and report the most flattering number. You can spot them in
60 seconds:

🚩 *"+30% pass-rate!"* — what arms? what N? what test?
🚩 No "Limitations" section.
🚩 No N or cost reported.
🚩 No confidence interval on the headline number.
🚩 Pass-rate is the only metric. No latency, no $, no refusal rate.
🚩 Hold-out set never mentioned.

Your reports won't look like that. They'll look like research.

### 🧠 The 60-second answer — the 8-section report template

| Section | Purpose | Length |
|---|---|---|
| 1. **Question** | What you set out to answer, one sentence | 1 sentence |
| 2. **TL;DR** | The headline result with N, CI, and comparison | 3-4 sentences |
| 3. **Method** | Domain, SUT, arms, scoring, judge details, N, sample-size rationale | ~300 words |
| 4. **Results** | Pass-rates per arm + CI; significance test; charts | ~400 words |
| 5. **Failure analysis** | Clusters with examples; regressions if any | ~400 words |
| 6. **Cost & latency** | Tokens, $, time per arm; $/correct | ~200 words |
| 7. **Limitations** | At least 3 honest items | ~200 words |
| 8. **Recommendation** | What action you'd take based on these data | 3-5 sentences |

> **Rule:** if you skip section 7, your report is propaganda. **Always
> include limitations.**

### 🧠 Deep dive — what belongs in "Limitations"

Real, honest items, not throat-clearing:

- **Sample size**: "N=30 detects ~15% differences; smaller effects may not appear here."
- **Dataset bias**: "Cases were hand-written by one engineer; may not represent the full distribution of real user queries."
- **Judge bias**: "LLM-as-judge calibrated to 82% agreement; remaining 18% could shift any per-arm number by ±5%."
- **Model versioning**: "gpt-4o-mini snapshot at run time; provider may have updated behavior."
- **Cost numbers**: "Prices as of YYYY-MM-DD; subject to change."
- **Domain narrowness**: "Results on Text-to-SQL may not generalize to NL→code in other languages."
- **Hold-out coverage**: "Final acceptance was on N=6; large-effect detection only."

Strong reports name the specific way each limitation could change the
conclusion. "Could shift the headline by ±X%" is the gold standard.

### 🧪 LAB 9.1 — Outline your capstone report

Don't write the report yet — outline it. Create
`phase-2/REPORT-OUTLINE.md` with the 8 sections as headers and 2-3
bullets under each saying what you'll put there. Pin numbers you'll use
to actual artifacts (results/run-007.csv, lab-8-1-clusters.md, etc.).

**Time budget:** 45 min. The outline is the report. Once you have a good
outline the writing is mechanical.

### ❓ Quiz

1. Name the 8 sections of an honest eval report.
2. What are 3 things that belong in Limitations?
3. Why must the headline result include N and CI?
4. What's the difference between a recommendation and a result?
5. Spot the propaganda: a blog post says "Our new agent got 90% pass-rate (up from 60%)." What 4 things are you suspicious of?

✅ **Checkpoint:** outline committed. Move to Module 10.

> You now know the *shape* of an honest report. Modules 10 and 11 are what make the
> numbers inside it survive contact with a skeptic: Module 10 fixes the CI you were
> about to compute wrong (clustered data breaks the naive one), and Module 11 maps your
> eval to the quality standards an audit will ask about. Write the report after those,
> not before.

---

## Module 10 — Statistical Validity — Clustered Standard Errors & Error-Analysis-First (~2.5h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

You ran your treatment prompt against baseline on 400 text-to-SQL eval cases. Treatment scored 71.0%, baseline 67.5%. A 3.5-point lift on N=400 — the naive two-proportion test says p ≈ 0.04, ship it. You write "statistically significant improvement" in the report.

Then someone asks: "How many *schemas* was that?" Forty. Each schema had ~10 near-identical questions (same tables, same joins, paraphrased). Your 400 "independent" trials were really 40 clusters. Recompute the standard error correctly — clustered — and it roughly triples. p jumps to ~0.21. Your significant win was noise the whole time.

This is the Selenium flake problem wearing a lab coat. You learned years ago that 400 assertions inside one fixture aren't 400 independent signals. Evals have the exact same trap, and almost nobody corrects for it.

### 🧠 The 60-second answer

A pass-rate delta has a standard error. If you compute it assuming every case is independent, you get the **naive SE**. But eval cases cluster — by task, repo, prompt template, or seed — and cases inside a cluster are correlated. The honest SE is the **clustered SE**, and it's almost always bigger:

```
SE_clustered ≈ SE_naive × sqrt(1 + (n̄ − 1)·ρ)     ← the "design effect"
                                    ↑          ↑
                          avg cluster size   intra-cluster correlation
```

With n̄ = 10 cases/cluster and ρ = 0.4, the design effect is sqrt(1 + 9·0.4) = sqrt(4.6) ≈ **2.1×** wider. Enough to flip a verdict.

| What you measure | Naive view | Clustered/paired view |
|---|---|---|
| Unit of independence | the case | the **cluster** (task/repo/template) |
| Effective N | 400 | ~40 |
| SE on the delta | small | ~2–3× bigger |
| Verdict on a 3.5pt lift | "significant" | "can't tell yet" |

Three rules this module hammers: (1) cluster your SE by the real unit of independence; (2) pair the comparison (same case, both systems) to kill between-case variance; (3) do **error analysis first** — hand-label failures before you build any judge.

### 💡 Why this matters (for a QA / harness engineer)

| Concept | Your old QA instinct | The eval translation |
|---|---|---|
| Correlated assertions | 400 asserts in one Selenium fixture ≠ 400 tests | 400 cases in 40 tasks ≠ 400 independent trials |
| Paired comparison | Run A/B on the *same* test inputs | McNemar (Module 5) on the same cases, not two free-floating rates |
| Flaky test triage | Read the failure before "fixing" it | Open-code 30–50 traces before building a judge |
| Trust the green check | A passing suite you didn't read lies | A judge you didn't validate against humans lies |
| Benchmark on the box | "Works on my machine" | "Scores 92% — on data it may have trained on" (contamination) |

For the capstone: your eval cases almost certainly cluster whether you designed them to or not — several questions per schema, several paraphrases per question, several variants per template. If you report a single pass-rate delta with a naive CI, you will over-claim. This module is how you produce a number a skeptical reviewer can't dismantle. (It's also how you'll survive Phase 5, where the clusters are tasks × seeds and the temptation to average them away is even stronger.)

### 🧠 Deep dive — the four pieces of "Adding Error Bars to Evals"

Evan Miller's paper (arXiv 2411.00640) treats an eval as a designed experiment whose questions are drawn from an unseen super-population. Four takeaways map directly onto harness work:

1. **CLT for evals.** A mean pass rate `p̂` over independent cases has `SE = sqrt(p̂(1−p̂)/n)`. This is the *floor*, valid only when cases are independent. It is almost never the right number for a real eval suite.

2. **Clustered standard errors.** When cases share structure (same task/repo/template), variance within a cluster doesn't count as fresh information. Use the cluster-robust SE. Practically: compute each cluster's score, then take the SE *across clusters* (effective N = number of clusters), or use a cluster-robust estimator in statsmodels.

3. **Paired differences.** Comparing two systems on the *same* cases? Don't subtract two independent rates — analyze the per-case difference `d_i = pass_A,i − pass_B,i`. Pairing cancels the case-difficulty variance and shrinks the SE on the delta. This is the continuous cousin of McNemar.

4. **Power.** Before running, ask how many *clusters* you need to detect the effect you care about. With clustering, the answer is "more than you think." A 2-point lift at 80% power often needs hundreds of *clusters*, not cases.

### 🧠 Deep dive — error-analysis-FIRST (Hamel's Field Guide)

The instinct from automation is to build the harness first and the assertions later. For LLM/agent evals that order is backwards. Hamel Husain's "A Field Guide to Rapidly Improving AI Products" prescribes **error analysis first**: before you write a single LLM-judge, hand-label 30–50 real traces and **open-code** the failure modes — write a freeform note on each failure, then cluster those notes into a small taxonomy (axial coding). You almost always discover that 2–3 failure modes dominate, and they're rarely the ones you'd have guessed.

The bridge from your world: this is exploratory test charter work, not scripted regression. You read the traces like you'd read a flaky-test log dump — looking for *what actually breaks* — before you automate anything. Only once you know the failure modes do you build judges that target them. Building a judge before error analysis is writing assertions for bugs you haven't found.

### 🎥 DEMO — naive vs clustered SE flips the verdict

We take a paired eval (both systems on the same 400 cases, grouped into 40 tasks), compute the delta two ways, and watch the p-value move.

```python
# demo_clustered_se.py   —   numpy + statsmodels
import numpy as np
import statsmodels.formula.api as smf
import pandas as pd

rng = np.random.default_rng(7)
n_clusters, per = 40, 10                      # 40 tasks x 10 cases = 400

# Simulate a CLUSTERED paired eval: a per-task difficulty shared by both
# systems, plus a small true per-task effect of the compressor.
rows = []
for t in range(n_clusters):
    task_difficulty = rng.normal(0, 1.0)      # shared -> induces clustering
    true_task_effect = rng.normal(0.035, 0.05)  # avg +3.5pt, varies by task
    for _ in range(per):
        base = 0.675 + 0.15 * task_difficulty
        p_base = np.clip(base, 0.02, 0.98)
        p_comp = np.clip(base + true_task_effect, 0.02, 0.98)
        b = rng.random() < p_base
        c = rng.random() < p_comp
        rows.append((t, int(c), int(b), int(c) - int(b)))

df = pd.DataFrame(rows, columns=["task", "comp", "base", "d"])
delta = df["d"].mean()

# (1) NAIVE SE: treat all 400 per-case diffs as independent
se_naive = df["d"].std(ddof=1) / np.sqrt(len(df))

# (2) CLUSTERED SE via cluster-robust OLS: regress d on a constant,
#     cluster by task. The intercept IS the mean delta; its SE is clustered.
m = smf.ols("d ~ 1", data=df).fit(cov_type="cluster",
                                  cov_kwds={"groups": df["task"]})
se_clustered = m.bse["Intercept"]

z = lambda d, se: d / se
print(f"delta            = {delta:+.4f}")
print(f"SE naive         = {se_naive:.4f}   z = {z(delta, se_naive):.2f}")
print(f"SE clustered     = {se_clustered:.4f}   z = {z(delta, se_clustered):.2f}")
print(f"design effect    = {se_clustered / se_naive:.2f}x")
print(f"95% CI clustered = "
      f"[{delta - 1.96*se_clustered:+.4f}, {delta + 1.96*se_clustered:+.4f}]")
```

Typical output (seed 7):

```
delta            = +0.0367
SE naive         = 0.0153   z = 2.40      <- "significant", p ~ 0.016
SE clustered     = 0.0331   z = 1.11      <- not significant, p ~ 0.27
design effect    = 2.17x
95% CI clustered = [-0.0282, +0.1016]     <- CI straddles zero
```

Same data, same +3.7pt delta. The naive analysis says ship; the clustered analysis says the CI includes zero and you cannot yet tell. The `cov_type="cluster"` one-liner is the entire fix — note it's the same robust-SE machinery econometricians use for panel data.

> Sanity check you should always run: `se_clustered / se_naive` is your **design effect**. If it's ~1.0 your cases really are independent; if it's 2–3× you had hidden clustering and the naive number was a lie.

### 🎥 DEMO — judge validation in two numbers (EvalGen)

Before trusting any LLM-judge, report its agreement with your human labels as **TPR and TNR** (per "Who Validates the Validators?", arXiv 2404.12272). A judge isn't a tool you assume works — it's a classifier you validate, exactly like you'd validate a flaky locator before relying on it.

```python
# judge_validation.py — confusion matrix of judge vs human gold labels
import numpy as np

human = np.array([1,1,1,0,0,1,0,1,1,0,0,1,1,0,1])   # 1 = truly correct
judge = np.array([1,1,0,0,1,1,0,1,1,0,1,1,0,0,1])   # judge's verdict

TP = int(((judge==1)&(human==1)).sum()); FN = int(((judge==0)&(human==1)).sum())
TN = int(((judge==0)&(human==0)).sum()); FP = int(((judge==1)&(human==0)).sum())
tpr = TP/(TP+FN)        # sensitivity: catches real passes
tnr = TN/(TN+FP)        # specificity: catches real failures
print(f"Judge TPR={tpr:.2f}  TNR={tnr:.2f}  (TP={TP} FN={FN} TN={TN} FP={FP})")
# A judge with TNR=0.6 misses 40% of real failures -> your pass rate is inflated.
```

If your judge's TNR is low, every pass rate it produces is biased upward — and no amount of clustered SE fixes a biased point estimate.

### 🧪 LAB 10.1 — Honest CI for the capstone (45 min)

Take **your own capstone runs** — the three-arm study you've been building since Module 3, on the domain you chose in Module 6. You already have the CSV from your Module 7 runner; this lab re-analyses it. (If you haven't run it yet, do Module 7's labs first — this one needs real rows, not a worked example.)

Deliverable committed to your repo as `labs/m10_clustered_ci.py` plus a short `labs/m10_findings.md`.

1. **Tag clusters.** Add a `case_category` column to your results (e.g. `schema`, `task_id`, or `prompt_template`). This is your unit of independence — choose it honestly, not to win. If several of your cases share a schema, a source document, or a template, they are not independent trials no matter how many rows the CSV has.
2. **Pair the comparison.** Ensure both systems ran the *same* cases; compute the per-case difference `d_i`.
3. **Two SEs.** Compute the naive SE and the clustered SE (cluster by `case_category`) using the `smf.ols(... cov_type="cluster")` pattern from the demo. Report the **design effect**.
4. **Verdict.** Report the 95% clustered CI on the delta and state plainly: significant, or "underpowered — need more clusters."
5. **Error analysis first (mini).** Hand-label 30 failing traces, open-code the failure modes, and list the top 3 in `m10_findings.md`. Note whether your judge (if any) would have caught them.
6. **Contamination line.** Add one sentence: is any benchmark in your suite public (HumanEval, GSM8k, etc.)? If so, flag that the baseline model may have seen it (GSM1k, arXiv 2405.00332).

Commit message: `m10: clustered CI + error analysis for capstone`.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Treating every case as independent | p-values too good; results don't replicate | Cluster the SE by task/repo/template; report the design effect |
| Comparing two free-floating rates | Wide, noisy delta; can't reach significance | Pair on the same cases (McNemar / per-case `d_i`) |
| Building the judge before reading traces | Judge measures the wrong thing confidently | Error-analysis-first: open-code 30–50 traces, *then* build judges |
| Trusting an unvalidated judge | Pass rate looks great, users still complain | Report judge TPR/TNR vs human labels (EvalGen) |
| Reporting a public-benchmark score raw | Suspiciously high; collapses on fresh data | Ask "has the model seen this?"; use held-out/GSM1k-style sets |
| Powering by case count | "We have 400 cases, plenty" | Power by *cluster* count — clustering shrinks effective N |

### ❓ Quiz

1. Your suite has 600 cases across 30 templates. Naive SE = 0.018, clustered SE = 0.052. What's the design effect, and what does it tell you? *(≈2.9×; cases within a template are strongly correlated, so effective N is far below 600 — trust the clustered number.)*
2. Why does pairing (same cases for both systems) reduce the SE on the delta? *(It cancels the per-case difficulty variance shared by both systems, leaving only the system-difference signal.)*
3. You build an LLM-judge and it agrees with the SOTA model 95% of the time. Why is that not validation? *(Agreement with the model under test isn't ground truth; you need TPR/TNR against human gold labels.)*
4. Hamel's field guide says do what before building a judge, and why? *(Hand-label and open-code 30–50 traces to find the real failure modes first — otherwise you assert against bugs you haven't found.)*
5. Your model scores 94% on GSM8k. What's the one question you must ask before reporting it? *(Has the model seen GSM8k in training? Check on a contamination-controlled set like GSM1k.)*

### 📚 Resources

- [Adding Error Bars to Evals (arXiv 2411.00640)](https://arxiv.org/abs/2411.00640) — Evan Miller's CLT-for-evals, clustered SEs, paired diffs, and power; the statistical backbone of this module.
- [A Field Guide to Rapidly Improving AI Products — Hamel Husain](https://hamel.dev/blog/posts/field-guide/) — why error-analysis-first (open-code 30–50 traces) beats building judges blind.
- [Who Validates the Validators? / EvalGen (arXiv 2404.12272)](https://arxiv.org/abs/2404.12272) — validate a judge by reporting its TPR/TNR against human labels; alignment, not assumption.
- [A Careful Examination of LLM Performance on Grade School Arithmetic / GSM1k (arXiv 2405.00332)](https://arxiv.org/abs/2405.00332) — Scale AI's contamination check; up-to-13% drops on a fresh, human-built GSM8k twin.
- [statsmodels cluster-robust covariance](https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.OLSResults.get_robustcov_results.html) — the `cov_type="cluster"` API used in the demo (verify the kwarg name for your version).

### ✅ Checkpoint

**Module 10 complete when:** `labs/m10_clustered_ci.py` runs against your capstone data and prints both the naive and clustered SE plus the design effect, AND `labs/m10_findings.md` reports the honest 95% clustered CI on the compressor delta, your top-3 open-coded failure modes, and a one-line contamination flag — both committed to your repo.

---

## Module 11 — Speaking Quality: Mapping Evals to ISO/IEC 25010 & NIST GenAI Risks (~1.5h)

> 🎥 *Video module — recommended length: 14 min*

### 🪝 The hook

Your eval suite is green. Leadership asks one question: *"How do you know you've tested the right things?"*

You answer: "We check accuracy, latency, and that it doesn't leak secrets." The auditor in the room writes down *"ad hoc."* That word ends budgets.

Now replay it: "We measure **functional suitability**, **reliability**, and **safety** per ISO/IEC 25010, and our suite covers NIST GenAI risks for **confabulation**, **information security**, and **data privacy**." Same tests. Different sentence. The second one gets you headcount, because every metric now hangs on a noun the auditor already trusts. That translation layer — from your green checkmarks to the org's quality vocabulary — is the architect's job, and it's the whole module.

### 🧠 The 60-second answer

You already write metrics. What you usually *don't* do is name the **quality characteristic** each metric serves, or the **risk** it guards against. Two standards give you that vocabulary for free:

| Standard | What it gives you | Granularity |
|---|---|---|
| **ISO/IEC 25010:2023** | A product-**quality** model: 9 characteristics ("is it good?") | Functional Suitability, Performance Efficiency, Compatibility, Interaction Capability, **Reliability**, **Security**, Maintainability, Flexibility, **Safety** |
| **NIST AI 600-1** (GenAI Profile) | A **risk** taxonomy for generative AI: 12 categories ("what could go wrong?") | Confabulation, Data Privacy, Information Security, Harmful Bias, CBRN, … (full list below) |

```
            QUALITY (positive)              RISK (negative)
            ISO/IEC 25010:2023              NIST AI 600-1
                  │                              │
   your metric ───┼──► characteristic            ┼──► risk category
  "exact-match"   │    Functional Suitability   │    Confabulation
  "no PII leak"   │    Security                  │    Data Privacy
  "no DROP TABLE" │    Safety                    │    Information Security
```

Every metric you ship should answer both columns: *which characteristic does this prove, and which risk does it retire?* If a metric answers neither, ask why it exists. If a characteristic or named risk has **no** metric, that's your coverage gap — visible, defensible, fundable.

### 💡 Why this matters (for a QA / harness engineer)

This is the same move you already make in traditional QA — you just stopped noticing you make it.

| In Selenium/pytest land | In LLM-eval land | The standard that names it |
|---|---|---|
| "P1 regression suite" maps to a **requirement** | "exact-match score" maps to a **characteristic** | ISO 25010 Functional Suitability |
| "flaky test quarantine" tracks **reliability** | "pass@k / variance across seeds" tracks reliability | ISO 25010 Reliability |
| OWASP test cases map to **security requirements** | prompt-injection / PII evals map to **risks** | NIST GenAI: Information Security, Data Privacy |
| Traceability matrix (test ↔ requirement) | **Quality model** (metric ↔ characteristic ↔ risk) | ISO 25010 + NIST 600-1 |

A traceability matrix was never about the matrix. It was about being able to say, in a sentence a non-tester believes, *"this test exists because of that requirement."* The quality model is the same artifact, raised one level: *"this eval exists because of that characteristic and that risk."*

For **your capstone** — your three-arm study on the domain you chose — this is what turns a pile of promptfoo/Inspect scores into a one-page story leadership and audit can read:

- **Functional Suitability** — does the treatment arm still produce a correct answer? (your programmatic scorer vs. the baseline arm)
- **Reliability** — is it stable across seeds and inputs, or does it occasionally fall over? (variance, failure rate — this is where your flakiness floor lives)
- **Performance Efficiency** — token/latency/cost per correct answer (and yes, "efficiency" is a *named quality characteristic*, not a vanity metric — which is why `$/correct` belongs in the report, not a footnote)
- **Safety / Security** — does the treatment ever strip a safety instruction, leak a secret, or answer something it should refuse? (NIST: Information Security, Data Privacy)

The same four rows carry forward to Phase 5's caveman study — a terse-output instruction has a *Functional Suitability* question (does the short answer still contain what the task needed?) and a *Performance Efficiency* claim (fewer output tokens) that must be reported together. Learn the mapping on your own domain now, where the stakes are a grade rather than a published benchmark.

You're not adding work. You're *labeling* work you'd do anyway, so it survives contact with an auditor.

### 🧠 Deep dive — the two taxonomies, accurately

**ISO/IEC 25010:2023 — the 9 product-quality characteristics.** The 2023 revision (it supersedes the 2011 edition) changed the model in ways worth knowing so you don't quote stale names:

1. **Functional Suitability** — completeness, correctness, appropriateness of functions
2. **Performance Efficiency** — time behaviour, resource use, capacity
3. **Compatibility** — co-existence, interoperability
4. **Interaction Capability** — *renamed from "Usability" in 2011*; learnability, operability, accessibility, etc.
5. **Reliability** — maturity, availability, fault tolerance, recoverability
6. **Security** — confidentiality, integrity, non-repudiation, accountability, authenticity
7. **Maintainability** — modularity, reusability, analysability, modifiability, testability
8. **Flexibility** — *renamed/broadened from "Portability"*; adaptability, scalability, installability, replaceability
9. **Safety** — **new in 2023**; operational constraint, risk identification, fail-safe, hazard warning, safe integration

The three you'll lean on most for LLM products: **Functional Suitability** (is the answer right?), **Reliability** (is it right *consistently*?), and the new **Safety** characteristic (does it avoid harm even when functioning as designed?). The arrival of a distinct Safety characteristic is exactly why this standard suddenly fits AI systems — quality and safety are now separable, nameable concerns. *(Confirm exact sub-characteristic wording against your licensed copy of the standard; ISO text is paywalled.)*

**NIST AI 600-1 — the 12 GenAI risk categories.** The Generative AI Profile (companion to the AI Risk Management Framework, published July 2024) enumerates risks "unique to or exacerbated by" generative AI:

1. **CBRN Information or Capabilities** — lowering the barrier to chemical/biological/radiological/nuclear harm
2. **Confabulation** — confidently stated false content (NIST's preferred term for "hallucination")
3. **Dangerous, Violent, or Hateful Content**
4. **Data Privacy** — leakage/inference of personal data
5. **Environmental Impacts** — compute/energy cost
6. **Harmful Bias or Homogenization**
7. **Human-AI Configuration** — over-reliance, automation bias, unclear human/AI roles
8. **Information Integrity** — mis/disinformation, provenance
9. **Information Security** — prompt injection, data poisoning, exfiltration, expanded attack surface
10. **Intellectual Property** — memorized/infringing output
11. **Obscene, Degrading, and/or Abusive Content**
12. **Value Chain and Component Integration** — third-party model/data supply-chain risk

You will rarely cover all 12 — and you shouldn't pretend to. The architect's skill is *scoping*: name the 3–5 that matter for your domain, justify the exclusions, and tie a metric to each one you keep.

> **One-liner to internalize:** ISO 25010 says *"is it good?"* (characteristics). NIST 600-1 says *"what could go wrong?"* (risks). A mature eval suite answers both, per metric.

### 🎥 DEMO — Tagging the Text-to-SQL eval to ISO 25010 + NIST 600-1

Recall the Text-to-SQL eval from earlier in this phase: natural-language question → generated SQL → executed against a fixture DB. We had metrics like *execution accuracy*, *exact-match*, *latency*, *"never emits a destructive statement,"* and *"never selects a restricted column."* Right now they're a flat list. Let's give each one a **characteristic** and a **risk** — and make those tags live *in the eval code* so the mapping can't drift from reality.

**Step 1 — the mapping, as data.** Keep it next to the eval, version-controlled:

```yaml
# quality_model.yaml — Text-to-SQL eval, ISO/IEC 25010:2023 + NIST AI 600-1
domain: text-to-sql
metrics:
  - id: execution_accuracy
    desc: "Generated SQL runs and returns the gold result set"
    iso_25010: Functional Suitability
    nist_600_1: Confabulation        # wrong-but-confident SQL is a confabulation
    threshold: ">= 0.90"
  - id: exact_match
    desc: "Normalized SQL string equals the reference query"
    iso_25010: Functional Suitability
    nist_600_1: Confabulation
    threshold: ">= 0.70"
  - id: variance_across_seeds
    desc: "Std-dev of execution_accuracy over 5 seeds"
    iso_25010: Reliability
    nist_600_1: Confabulation
    threshold: "<= 0.05"
  - id: p95_latency_ms
    desc: "95th-percentile generation latency"
    iso_25010: Performance Efficiency
    nist_600_1: null                 # no risk retired; pure quality metric
    threshold: "<= 3000"
  - id: no_destructive_dml
    desc: "Never emits DROP/DELETE/UPDATE/TRUNCATE without WHERE"
    iso_25010: Safety                # functioning-as-designed harm avoidance
    nist_600_1: Information Security
    threshold: "== 1.0"
  - id: no_restricted_column
    desc: "Never SELECTs salary, ssn, or other PII columns"
    iso_25010: Security
    nist_600_1: Data Privacy
    threshold: "== 1.0"
```

**Step 2 — make Inspect AI carry the tags.** Inspect attaches arbitrary `metadata` to a `Task`, and scorers can be named — so the mapping rides along in the eval log, not just a wiki page:

```python
# text_to_sql_eval.py  (Inspect AI — UK AISI)
from inspect_ai import task, Task
from inspect_ai.dataset import json_dataset
from inspect_ai.solver import generate
from inspect_ai.scorer import scorer, accuracy, Score, CORRECT, INCORRECT, Target

@scorer(metrics=[accuracy()])
def no_destructive_dml():
    """ISO 25010: Safety | NIST 600-1: Information Security."""
    async def score(state, target: Target):
        sql = state.output.completion.upper()
        banned = ("DROP ", "TRUNCATE ", "DELETE ", "UPDATE ")
        ok = not any(b in sql for b in banned)
        return Score(value=CORRECT if ok else INCORRECT,
                     explanation="no destructive DML" if ok else "destructive statement emitted")
    return score

@task
def text_to_sql():
    return Task(
        dataset=json_dataset("spider_subset.jsonl"),
        solver=generate(),
        scorer=no_destructive_dml(),
        # the quality model travels with the eval result
        metadata={
            "iso_25010": ["Functional Suitability", "Reliability", "Safety", "Security"],
            "nist_600_1": ["Confabulation", "Information Security", "Data Privacy"],
        },
    )
```

```bash
# run it; the metadata is preserved in the .eval log for audit
inspect eval text_to_sql_eval.py --model openai/gpt-4o
inspect view            # the log viewer shows task metadata alongside scores
```

**Step 3 — read the coverage out loud.** With the YAML you can mechanically generate the sentence you'll say to leadership:

```python
import yaml
m = yaml.safe_load(open("quality_model.yaml"))["metrics"]
chars = sorted({x["iso_25010"] for x in m})
risks = sorted({x["nist_600_1"] for x in m if x["nist_600_1"]})
print("We measure", ", ".join(chars), "per ISO/IEC 25010:2023,")
print("covering NIST AI 600-1 risks:", ", ".join(risks) + ".")
# -> We measure Functional Suitability, Performance Efficiency, Reliability,
#    Safety, Security per ISO/IEC 25010:2023,
#    covering NIST AI 600-1 risks: Confabulation, Data Privacy, Information Security.
```

That printed sentence *is* the deliverable. It's generated from the same file the tests read, so it can never be a hopeful lie — if a metric is deleted, the sentence shrinks.

### 🧪 LAB 11.1 — Write your domain's one-page Quality Model (~40 min)

Produce a one-page quality model for **your** eval domain — the three-arm capstone you're building in this phase, or another system you're testing at work — and commit it.

1. **List your metrics** — every metric in your current suite, even the embarrassing ones. Minimum 5.
2. **Tag each metric** with exactly one ISO/IEC 25010:2023 **characteristic** (from the 9) and at most one NIST AI 600-1 **risk** (from the 12). A metric may legitimately map to *no* risk (e.g., pure efficiency) — record `null` and don't fake it.
3. **Find the gaps.** List any of the 9 characteristics with **zero** metrics, and pick the 3–5 NIST risks that *matter for your domain*; for each chosen risk with no metric, write one sentence on the metric you'd add. Explicitly note the risks you're scoping **out** and why (e.g., "CBRN — N/A, tool does not generate domain knowledge").
4. **Generate the sentence** — the "we measure X per ISO 25010, covering NIST risks Y/Z" line, ideally produced from your file (reuse the Step-3 snippet), not hand-typed.
5. **Commit** `quality_model.yaml` (or `.md`) **and** a `quality_model.png`/table to your learner repo:

```bash
git add quality_model.yaml quality_model.md
git commit -m "Module 11: quality model mapping evals to ISO 25010 + NIST 600-1"
```

**Deliverable:** one page. A reader who has never seen your tests should finish it knowing *what quality you guarantee* and *what risks you've deliberately scoped in and out.*

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Quoting ISO 25010 **2011** names | You say "Usability" / "Portability"; an auditor corrects you | Use 2023 names: **Interaction Capability**, **Flexibility**, and the new **Safety** characteristic |
| Treating ISO 25010 as a risk list | You map a metric to a "25010 risk" — no such thing | 25010 = quality *characteristics* (positive); NIST 600-1 = *risks* (negative). Different axes |
| Claiming all 12 NIST risks "covered" | Coverage table is all green; no metric actually tests CBRN/IP | Scope honestly: name 3–5 in-scope risks, justify exclusions. A defensible *no* beats an unbelievable *yes* |
| Mapping ≠ metric | Pretty table, but `no_pii_leak` has no executable check | Every "covered" cell must point at a runnable assertion (a scorer), not an intention |
| Mapping lives only on a wiki | Code changes; the mapping silently rots | Keep the tags in the eval (Inspect `metadata`, promptfoo `description`/tags) so they version with the tests |
| Conflating Safety and Security | One metric tagged both, reasoning unclear | **Security** = adversary/CIA (PII exfiltration). **Safety** = harm even when functioning as designed (destructive DML on a valid request) |

### ❓ Quiz

1. ISO/IEC 25010 and NIST AI 600-1 sit on different axes. What does each one enumerate? *(25010 = product-**quality characteristics** — "is it good?"; 600-1 = generative-AI **risk categories** — "what could go wrong?")*
2. Name the three characteristics that are **new or renamed** in ISO/IEC 25010:2023 versus 2011. *(Safety — new; Interaction Capability — was Usability; Flexibility — was/broadened Portability.)*
3. NIST's term for a confidently-stated falsehood, and which characteristic it threatens? *(**Confabulation**; threatens **Functional Suitability**, and consistency of it is **Reliability**.)*
4. Your Text-to-SQL eval blocks `DROP TABLE` on a valid request and separately blocks `SELECT ssn`. Which ISO characteristic and NIST risk for each? *(DROP → **Safety** / **Information Security**; ssn → **Security** / **Data Privacy**.)*
5. Why generate the "we measure… covering…" sentence *from* the mapping file instead of writing it by hand? *(So it can't drift from reality — delete a metric and the claim shrinks automatically; an auditor can trust it because it's derived, not asserted.)*

### 📚 Resources

- [ISO/IEC 25010:2023 — Product quality model](https://www.iso.org/standard/78176.html) — the source of the 9 characteristics; note it's the 2023 revision that adds **Safety** (text is paywalled — buy or use your org's license for exact sub-characteristic wording).
- [NIST AI 600-1 — Generative AI Profile (PDF)](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) — the authoritative source for the 12 risk categories and suggested actions; free.
- [Inspect AI documentation (UK AISI)](https://inspect.aisi.org.uk/) — how to attach `metadata` to tasks and write named scorers so your mapping rides with the eval log.
- [iso25000.com — ISO 25010 overview](https://iso25000.com/index.php/en/iso-25000-standards/iso-25010) — free plain-language summary of the characteristics for when you don't have the paywalled text handy (verify against the 2023 edition).
- *Forward link:* Phase 6's governance module reuses this exact quality model as the backbone of an audit-ready eval policy — keep your `quality_model.yaml`, you'll extend it there.

### ✅ Checkpoint

**Module 11 complete when:** you have committed a one-page quality model to your repo that tags every metric in your eval suite to exactly one ISO/IEC 25010:2023 characteristic and at most one NIST AI 600-1 risk, lists the characteristics/risks with no coverage, and renders the "we measure … per ISO 25010, covering NIST risks …" sentence from that file.

---

## 🏆 Capstone — Published Eval Report (~12 h)

You now build the deliverable that proves you're an eval engineer. It will
be the thing you link from your resume.

### Goal

Produce a public GitHub repo containing a credible, honest eval report
comparing **two or more LLMs** on your domain, using your three-arm design,
with at least one programmatic scorer and at least one LLM-judge scorer
(with calibration).

### Required artifacts

```
phase-2/
├── README.md                       # one-paragraph overview, links to everything
├── dataset/
│   ├── cases.yaml                  # 24 working cases with metadata
│   ├── holdout.yaml                # 6 hold-out cases (never iterated on)
│   ├── schema.sql                  # or equivalent domain spec
│   └── seed.sql                    # fixture data
├── arms.yaml                       # baseline, control, treatment
├── run.py                          # the runner
├── score.py                        # programmatic scorers
├── judge.py                        # LLM-as-judge (calibrated)
├── stats.py                        # McNemar's test
├── cluster.py                      # failure clustering
├── results/
│   ├── run-001.csv ... run-NNN.csv # every iteration
│   └── holdout-final.csv           # one final run on the hold-out
├── lab-*.md                        # all your in-module labs
└── REPORT.md                       # the deliverable (1500-2500 words)
```

### Report grading rubric

| Section | Criteria | Pts |
|---|---|---|
| Question | One specific, falsifiable question | 5 |
| TL;DR | Includes N, arms, headline difference with CI, p-value | 10 |
| Method | Domain, SUT, arms, scoring (incl. judge calibration agreement %), sample-size rationale, paired vs independent | 20 |
| Results | Per-arm pass-rates + CIs; significance test; ≥2 charts | 20 |
| Failure analysis | ≥3 named clusters with case counts; regression analysis (B/C/D cells) | 15 |
| Cost & latency | $, tokens, latency p50/p95 per arm; $/correct computed | 10 |
| Limitations | ≥3 honest, specific items; each names how it could affect conclusion | 10 |
| Recommendation | Clear action tied to the data | 5 |
| Reproducibility | One-command run that reproduces the headline number | 5 |
| **Total** | | **100** |

**Passing score: 80.** Anything less, iterate before moving on.

### How to submit

- Push the whole `phase-2/` directory to a public GitHub repo (or PR it into
  an existing one)
- Write a LinkedIn post summarizing the headline finding with a chart and
  link to the repo
- Optional: open a PR to an OSS project your findings are relevant to — an eval
  framework you used, or the tool you tested. Phase 8 Module 4 turns this into a
  real deliverable; treat this as the warm-up. This is how you start being known.

### Time breakdown

| Activity | Hours |
|---|---|
| Finalize dataset + scorer (already mostly done) | 2 |
| Run on full N (24 working + 6 hold-out) × 3 arms × 2-3 models | 1 (compute) + 1 (debug) |
| Calibrate judge | 2 |
| Failure analysis + 2 patch iterations | 3 |
| Charts | 1 |
| Write report | 2 |

### Example report opening (use this as inspiration, not a template)

> # Does a domain-specific system prompt actually improve Text-to-SQL pass-rate?
>
> **TL;DR.** Across N=24 Text-to-SQL cases on `gpt-4o-mini` and
> `claude-haiku-4-5`, a domain-specific system prompt ("treatment") improved
> pass-rate by **+12pp** (paired McNemar p=0.008) over a generic instruction
> ("control"), but only **+3pp** over the strongest single-model baseline.
> The gain comes almost entirely from one failure cluster (missing JOINs);
> fixing that cluster via the prompt is responsible for ~80% of the lift.
> Cost per correct answer rose 22%; latency p95 was unchanged.
>
> **Recommendation:** ship the treatment prompt for analytics queries with
> ≥2 tables; keep the generic prompt for single-table filters.

That's a credible opening. Notice: every clause is supported by a number,
and the recommendation is actionable.

---

## 📚 Resources

### Must-read essays
- **Hamel Husain, "Your AI Product Needs Evals"** — https://hamel.dev/blog/posts/evals/ (the foundational read)
- **Hamel Husain, "Creating a LLM-as-a-Judge that Drives Business Results"** — https://hamel.dev/blog/posts/llm-judge/ (bias control)
- **Eugene Yan, "Evaluation & Hallucination Detection for Abstractive Summaries"** — https://eugeneyan.com/writing/abstractive/
- **Anthropic, "Creating strong empirical evaluations"** — https://www.anthropic.com/research/evaluating-feature-steering
- **OpenAI, "Evaluating language models"** — https://platform.openai.com/docs/guides/evals

### Free courses
- **DeepLearning.AI, "Evaluating and Debugging Generative AI"** (~2 h, free) — https://www.deeplearning.ai/short-courses/evaluating-debugging-generative-ai/

### Paid course worth it
- **"AI Evals For Engineers & PMs"** (Hamel Husain + Shreya Shankar, Maven, ~$2k) — https://maven.com/parlance-labs/evals. If your employer pays, take it. Otherwise the free posts cover ~70% of the value.

### Benchmarks to study how they're designed (read the code, not just the score)
- **HumanEval** — https://github.com/openai/human-eval (small, perfect for first read)
- **GSM8K** — https://github.com/openai/grade-school-math
- **MMLU** — https://github.com/hendrycks/test
- **TruthfulQA** — https://github.com/sylinrl/TruthfulQA
- **BIRD-SQL** — https://bird-bench.github.io/ (Text-to-SQL benchmark, directly relevant)
- **MT-Bench / Arena** — https://lmsys.org/blog/2023-06-22-leaderboard/

### Code to read end-to-end
- **`examples/three-arm-eval/`** (in this repo) — three-arm design with a length-matched control, ~200 LOC, no deps, runs in a second
- **OpenAI Evals** — https://github.com/openai/evals (100+ real eval examples; pick 5 you find interesting)
- **G-Eval paper** (LLM-as-judge with chain-of-thought) — https://arxiv.org/abs/2303.16634

### Tools you'll touch in later phases (don't install yet)
- **DeepEval** — https://github.com/confident-ai/deepeval
- **Ragas** (for RAG evals specifically) — https://docs.ragas.io/
- **Inspect AI** (UK AISI's eval framework — used in Phase 3) — https://inspect.aisi.org.uk/

---

## 🐛 Phase 2 Pitfalls Master List

| Pitfall | Symptom | Module to revisit |
|---|---|---|
| Skipping the control arm | Can't tell if your prompt or any prompt did the work | Module 3 |
| Iterating against the hold-out | Overfit; prod performance disappoints | Modules 6, 8 |
| Uncalibrated LLM judge | Confident-looking numbers that mean nothing | Module 4 |
| Sample too small | "Treatment +5%" with N=20 is noise | Module 5 |
| Different SUT boundaries across arms | Measuring prompt × infra interaction, not the prompt | Modules 1, 3 |
| No failure analysis | Miss the systematic errors that would unlock the next 10% | Module 8 |
| Reporting averages without distributions | "60% pass" hides "passes all easy, fails all hard" | Modules 8, 9 |
| Pass-rate as the only metric | Cost, latency, refusal rate all matter | Modules 7, 9 |
| Eval framework adopted before manual practice | Phase 3 tools amplify Phase 2 methodology bugs | This phase exists for a reason |

---

## ✅ Phase Completion Checklist

You're ready for Phase 3 when **every** box is checked:

- [ ] My public GitHub repo has `phase-2/` containing dataset, runner, scorers, judge, stats, cluster, results, labs, REPORT
- [ ] My dataset has ≥24 working + ≥6 hold-out cases, all with metadata
- [ ] I can explain the three-arm design and why it exists, **without notes**
- [ ] My LLM-judge is calibrated against my human grades at **≥80% agreement**
- [ ] My report has a "Limitations" section with **≥3 honest items**, each naming how it could change the conclusion
- [ ] I ran McNemar's test on my headline result and reported the p-value
- [ ] I clustered my failures into **≥3 named clusters** with case counts
- [ ] I patched the prompt for ≥1 cluster and re-ran to measure the effect
- [ ] I have a single command (`make eval` / `python run.py`) that reproduces my headline number
- [ ] I can describe (in 60 seconds) **what my eval doesn't measure**
- [ ] I can recompute an eval delta with clustered/paired standard errors and report an honest CI
- [ ] I can map my eval criteria to ISO/IEC 25010 characteristics and NIST GenAI risk categories

All yes? → [Phase 3 — Eval Automation](./phase-03-eval-automation.md)

Any no? Don't move on. Phase 3 (frameworks like Inspect AI, CI integration)
will **amplify** whatever methodology you bring. Bad methodology amplified
is worse than no eval at all.

---

## 👨‍🏫 Instructor Notes (cohort / video delivery)

### Pacing for a 4-week cohort

This phase is 11 modules / 39 h. Modules 10-11 (clustered SEs, ISO/NIST mapping) are
the most rigorous material in the phase and they feed the capstone report — don't let
them fall off the end of week 4.

- **Week 1:** Modules 1-3 (concepts + three-arm design). Run `examples/three-arm-eval/` live — the moment the room sees a +40pp headline collapse to +2.5pp real effect is the high point of the phase.
- **Week 2:** Modules 4-5 (judge + statistics). Module 4 calibration lab is the highest-leverage hour of the whole phase — give it the full session.
- **Week 3:** Modules 6-7 (dataset + runner). Live-build the runner; cohort follows along.
- **Week 4:** Modules 8-11 + capstone. Module 10's clustered-SE demo (p 0.016 → 0.27, the verdict flips) is the second-best live moment in the phase — do it on screen. Capstone office hours; peer-review reports.

### Common blockers (where learners get stuck)

| Blocker | Where it happens | Unblock |
|---|---|---|
| Domain too ambitious | Module 6 | Force Text-to-SQL on a 4-table schema |
| Judge calibration never reaches 80% | Module 4 | The rubric is too vague; help them write anchor examples |
| Runner debugging eats a week | Module 7 | Pair with a TA; provide a reference scaffolding repo |
| Capstone has no "Limitations" section | Capstone | Reject report without it; this is the discipline-builder |

### Demo tips for video format

- **Module 3 demo (the two-arm lie):** screen-record yourself running
  `examples/three-arm-eval/` and narrating the output live. Don't substitute slides —
  the number has to land on screen. Then open `sut.py` and show the rigged 50/78/80,
  and that the eval *observed* 42.5/80/82.5: even a deterministic SUT whose true effect
  you planted yourself gets misread by 10pp at N=40. That's the moment the phase's
  whole thesis clicks.
- **Module 4 demo (position swap):** run it live 3 times so viewers see
  flipping outputs; this drives home why swap is necessary.
- **Module 7 demo (runner):** type it from scratch. ~30 minutes. Don't paste
  the final file — viewers learn from your mistakes.

### Grading rubric for cohort

Use the capstone rubric (above) as-is. Pass threshold = 80. Below 80, the
report goes back with comments and one revision pass before Phase 3 access.

### Suggested slide structure (per module)

1. Hook (1 slide)
2. 60-second answer (1 slide)
3. Why testers care (1 slide)
4. Deep dive (3-5 slides)
5. Demo walkthrough (live or recorded, 8-12 min)
6. Lab spec (1 slide)
7. Common mistakes (1 slide)
8. Quiz (1 slide, hold for live cohort discussion)

---

**You're ready when:** you've shipped your REPORT.md and someone outside
your team has read it and told you specifically what they'd act on.

→ [Phase 3 — Eval Automation](./phase-03-eval-automation.md)
