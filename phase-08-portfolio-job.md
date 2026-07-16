# Phase 8 — Portfolio & Career

> **Bootcamp Phase 8** · 2–3 weeks · ~25.5 hours · 9 modules + capstone
> **Prereq:** Phases 0-7 complete

---

## 👋 Welcome to the final phase

You've built a working harness. Operated it in production. Built your
own agents. You have the skills.

Phase 8 is about **making those skills legible to people who hire**.
Most QA-to-AI transitioners have the chops but lose offers because they
can't articulate what they built or position themselves in a market
that's still inventing its titles.

The phase is short and shippable: 1-page portfolio site, 3 written
case studies, 1 OSS contribution, 1 talk, a resume rewrite, interview
prep, and a salary-negotiation plan. By the end you have a job-search
ready presence — and a structured weekly habit to keep your skills
fresh.

### 🎯 What you'll be able to do at the end of this phase

- Run a focused, time-bounded job search for AI-quality roles
- Present your work with concrete metrics and trade-offs
- Defend your harness in a system-design interview
- Negotiate AI-eng band compensation (typically 20-50% above
  classical-QA bands at the same level)
- Sustain a weekly habit of staying current after the bootcamp ends

### ⏱️ Time budget

| Modules | Hours |
|---|---|
| Module 1 — Portfolio site | 3 h |
| Module 2 — Case-study writing | 5 h |
| Module 3 — Conference talk / demo | 3 h |
| Module 4 — OSS contribution | 5 h |
| Module 5 — Resume positioning | 2 h |
| Module 6 — Interview prep | 3 h |
| Module 7 — Networking & community | 1 h |
| Module 8 — Salary negotiation | 1 h |
| Module 9 — Your weekly intake & where you get hired | 1.5 h |
| **Capstone — Portfolio launch + first 5 applications** | 1 h |
| **Total** | **25.5 h** |

### 💰 Cost budget

| Item | Est. cost |
|---|---|
| Domain name (optional) | $12/yr |
| Hosting (GitHub Pages / Streamlit Cloud / Vercel) | Free |
| Conference / meetup registration | $0-50 |
| **Total Phase 8** | **<$70** |

---

## Module 1 — Portfolio Site (~3 h)

> 🎥 *Video module — recommended length: 15 min*

### 🪝 The hook

A hiring manager spends ~25 seconds on a resume. They spend ~3 minutes
on a portfolio if it loads fast and the headline metric jumps out.
Your portfolio is a *higher-bandwidth* communication channel than your
resume. Use it.

### 🧠 The 60-second answer — what the portfolio site must do

Within 10 seconds of landing:
1. State your specialty: "I test AI agents and run evaluation harnesses"
2. Show **one** concrete headline result with a number
3. Link to your live dashboard from Phase 6
4. Link to your harness repo

Below the fold:
- 3 case studies (Module 2)
- One talk video (Module 3)
- Resume / CV PDF download
- Contact (email + Calendly + GitHub + LinkedIn)

That's it. No "skills" section with 40 logos. No multi-page nav.

### 🧠 Deep dive — three site templates that work

| Template | Stack | Effort | Best for |
|---|---|---|---|
| **GitHub Pages + minimal HTML** | static | 30 min | Engineers who want one URL |
| **Astro / Eleventy** | static SSG | 2 hr | Polished personal brand |
| **Notion public page** | Notion | 30 min | Writers; less control |

For this phase, GitHub Pages is enough.

### 🎥 DEMO — a minimal portfolio page

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>YOUR NAME — AI QA / Evaluation Engineer</title>
<meta name="description" content="I build evaluation harnesses for LLM agents.">
<style>
body { font-family: -apple-system, system-ui, sans-serif; max-width: 720px; margin: 4rem auto; padding: 0 1rem; line-height: 1.6; color: #222; }
h1 { font-size: 2rem; margin-bottom: 0; }
.tagline { color: #666; font-size: 1.1rem; }
.headline { background: #f0f8ff; padding: 1.5rem; border-left: 4px solid #0066cc; margin: 2rem 0; }
.headline strong { font-size: 1.3rem; }
.case { border: 1px solid #ddd; padding: 1rem; margin: 1rem 0; border-radius: 6px; }
a { color: #0066cc; }
</style>
</head>
<body>
<h1>YOUR NAME</h1>
<p class="tagline">AI Quality / Evaluation Engineer · ex-QA Automation</p>

<div class="headline">
<strong>I cut Copilot CLI's token cost by 38% with no measurable quality loss.</strong>
<br>I built the eval harness that proved it.
<br><a href="https://YOUR-DASHBOARD-URL">📊 Live dashboard</a> · <a href="https://github.com/YOU/agent-harness">📁 Harness repo</a>
</div>

<h2>Case studies</h2>
<div class="case">
<h3><a href="/case-1-caveman.html">Caveman vs Copilot: a controlled comparison</a></h3>
<p>3,000-word writeup of the experimental harness — 90 runs across 3 models, 6 task categories. Cost / quality / latency trade-offs and the decision framework.</p>
</div>
<div class="case">
<h3><a href="/case-2-drift.html">Catching silent model drift in production</a></h3>
<p>The detector that caught a snapshot upgrade before our users did.</p>
</div>
<div class="case">
<h3><a href="/case-3-judge.html">Building a judge agent that agrees with humans 87% of the time</a></h3>
<p>Calibration set, rubric design, and the pairwise trick that fixed self-bias.</p>
</div>

<h2>Talk</h2>
<p><a href="https://YOUTUBE-OR-VIMEO-URL">"How a QA tester built and broke an AI eval harness" — 18 min</a></p>

<h2>Open-source</h2>
<ul>
<li><a href="OSS-PR-URL">Contribution to [PROJECT] — added [thing]</a></li>
</ul>

<h2>About me</h2>
<p>I spent N years in QA / test automation (Selenium, Playwright, CI/CD). In 2026 I shifted to AI evaluation — building harnesses for LLM agents and the operational systems around them. <a href="/resume.pdf">Resume (PDF)</a>.</p>

<h2>Contact</h2>
<p>📧 <a href="mailto:you@example.com">you@example.com</a> · <a href="https://github.com/YOU">GitHub</a> · <a href="https://linkedin.com/in/YOU">LinkedIn</a> · <a href="https://cal.com/YOU/intro">Book a 15-min chat</a></p>
</body>
</html>
```

### 🧪 LAB 1.1 — Build and deploy your portfolio

1. Pick a template (GitHub Pages recommended).
2. Implement the page above with your real numbers.
3. Deploy to a public URL.
4. Test on mobile (most hiring managers browse from phones).

Commit the source to a repo named `YOUR-NAME.github.io`. Verify it
loads in <1 second.

### 🐛 Common mistakes in Module 1

| Mistake | What goes wrong |
|---|---|
| 12-page elaborate site | Hiring manager bounces |
| No headline metric | "Just another QA portfolio" |
| Numbers without context | "38%" but on what dataset, with what N? |
| Linking to private dashboard | They can't see your work |
| No mobile testing | Half your traffic bounces |
| "Hire me" tone | Confidence not desperation |

### ❓ Quiz

1. What 4 things must the portfolio show within 10 seconds?
2. Why GitHub Pages over more complex stacks for the bootcamp?
3. Why include a number in the headline?

✅ **Checkpoint:** lab 1.1 done; portfolio URL live → Module 2.

---

## Module 2 — Case-Study Writing (~5 h)

> 🎥 *Video module — recommended length: 22 min*

### 🪝 The hook

A case study is **proof of work**. It's also the artifact recruiters
forward to hiring managers as "here's what they actually did."

A bad case study reads like a project description. A good one reads
like a research paper *for a generalist audience* — concrete, honest,
with numbers and trade-offs.

### 🧠 The 60-second answer — the STAR-Q template

For each case study:

| Section | Length | Purpose |
|---|---|---|
| **S**ituation | 1 paragraph | What problem were you facing? |
| **T**ask | 1 paragraph | What specifically did you take on? |
| **A**ction | 3-5 paragraphs | What you built, with code/screenshots/diagrams |
| **R**esult | 1 paragraph + metrics table | What changed; numbers |
| **Q** (Reflection) | 1 paragraph | What you'd do differently |

Target length: **800-1500 words**. Read-time 4-7 minutes.

### 🧠 Deep dive — what makes case studies persuasive

Three things separate convincing case studies from forgettable ones:

1. **Specific numbers, not vague claims.** "38% token reduction" beats
   "significant token savings." "p<0.001" beats "statistically
   significant."

2. **Honest trade-offs.** Mention what you tried that *didn't* work.
   Mention where caveman *underperformed*. The reader trusts you more.
   This is the single biggest separator.

3. **One concrete decision point.** Every case study should end with
   "and here's the call we made." Decisions show judgment; descriptions
   don't.

### 🎥 DEMO — case study skeleton (case 1: caveman vs Copilot)

```markdown
# Caveman vs Copilot: A Controlled Comparison

## Situation
Modern coding agents like Copilot CLI burn tokens by emitting verbose
reasoning. A community skill called "caveman" prompts the model to be
terse. The question: does caveman save real money without hurting real
work? Nobody had published numbers.

## Task
Build a fair, reproducible comparison: same tasks, same models, same
scorers, with caveman as the only treatment. Decide if I'd ship it.

## Action

### The harness
I built a 6-layer harness in Python:
[diagram]
- 60 tasks across 6 categories (bug-fix, refactor, doc-gen, SQL,
  research, multi-turn)
- 2 arms: Copilot CLI control / Copilot CLI + caveman treatment
- 3 models: claude-3-5-sonnet-20241022, gpt-4o-mini, gpt-4o
- 3 random seeds per cell (54 cells × 3 = 162 runs)

### Key design choices
- **Surgical injection.** Caveman was applied only to the model under
  test, not to scorers or judges.
- **Pairwise judge.** Outputs were graded side-by-side rather than
  in isolation — removes absolute-score drift.
- **Effect size.** Cohen's d alongside p-values to avoid p-hacking
  with N=162.

### What I built
[Link to repo · screenshots of CI · dashboard URL]

## Result
| Metric | Control | Treatment | Δ | p |
|---|---|---|---|---|
| Pass-rate | 78% | 76% | -2pp | 0.31 |
| Tokens/task | 4,280 | 2,660 | -38% | <0.001 |
| Cost/correct | $0.018 | $0.012 | -33% | <0.001 |
| Latency p50 | 12.3s | 9.1s | -26% | 0.002 |

**Where caveman lost:** doc-generation tasks (-7pp pass rate, p=0.04).
The terse prompt drops the structure docs need.

**Decision:** ship caveman for everything *except* doc-generation
workflows. Estimated annual savings on our team ~$8K.

## Reflection
What I'd do differently:
- Add a third arm: caveman-light (less aggressive). The doc loss
  suggests the prompt is over-tuned.
- Pre-register the analysis plan. I ran the t-tests after looking at
  the data; in retrospect this risks confirmation bias.
- Expand to 10 categories. 6 doesn't cover enough surface for
  generalizable claims.
```

### 🧪 LAB 2.1 — Write all 3 case studies

Required topics:

1. **The headline experiment** (Phase 5 / your harness comparison)
2. **A failure detection story** (Phase 6 — drift, adversarial, or
   safety catch)
3. **A build / debug story** (Phase 7 — your ReAct or judge agent
   journey)

Each follows STAR-Q. Each 800-1500 words. Each linked from the portfolio.

Commit to your `YOUR-NAME.github.io` repo.

### 🧪 LAB 2.2 — Have someone read your case studies

Send to:
- 1 engineer (technical accuracy)
- 1 non-engineer (does the story make sense?)
- 1 hiring manager if you know one (does this make you stand out?)

Iterate on at least 1 round of feedback.

### 🐛 Common mistakes in Module 2

| Mistake | Why it hurts |
|---|---|
| Vague metrics ("significant improvement") | Reads as marketing |
| Hiding failures | Reader doesn't trust you |
| Process-focused, not decision-focused | "I learned a lot" — so what? |
| Too long | Nobody finishes 4000 words |
| Code-walls without explanation | Loses non-engineers |
| Generic title | Doesn't show in search / scan |

### ❓ Quiz

1. What does STAR-Q stand for?
2. What are the 3 separators of a convincing case study?
3. Why must every case study end with a "decision made"?
4. Target word count?

✅ **Checkpoint:** labs 2.1 + 2.2 done; 3 case studies live → Module 3.

---

## Module 3 — Conference Talk / Recorded Demo (~3 h)

> 🎥 *Video module — recommended length: 12 min*

### 🪝 The hook

A 15-minute recorded talk multiplies your reach. One hiring manager
shares it in Slack. Five engineers watch. One reaches out. This is the
**unreasonable ROI** activity of Phase 8.

You don't need a real conference. You need a recording. Submit to
local meetups as a bonus.

### 🧠 The 60-second answer — the 15-minute talk template

| Min | Section |
|---|---|
| 0-1 | Hook: a counterintuitive result with a number |
| 1-3 | Why this matters (the problem) |
| 3-6 | What I built (architecture diagram) |
| 6-10 | One specific failure I caught (the war story) |
| 10-13 | Decision + impact |
| 13-15 | What I'd do differently + Q&A pointer |

### 🧠 Deep dive — what to avoid

- ❌ Long introduction of yourself (1 sentence is enough)
- ❌ "Agenda" slide (waste of 30 seconds)
- ❌ Live coding (something breaks; you panic)
- ❌ Tutorial mode ("first you `pip install...`")
- ❌ Reading slides verbatim

What to do:
- ✅ Talk over a static screenshot of the dashboard
- ✅ One war story with concrete numbers
- ✅ End strong: "the lesson for testers is..."
- ✅ Practice 3x; record with OBS

### 🧪 LAB 3.1 — Record your talk

Tools: OBS (free), Loom (free tier ok). 1920x1080. Decent mic.

Slide deck: keynote or Google Slides; 8-12 slides max.

Upload to YouTube unlisted at first. Embed on portfolio.

Stretch: submit talk to:
- Your local Python meetup
- Your local QA / testing meetup
- A virtual conference (try PyCon's CfP, EuroPython, Test Automation Days)

### 🐛 Common mistakes in Module 3

| Mistake | Effect |
|---|---|
| 45-minute version of a 15-min talk | Nobody watches all of it |
| No audio level check | Inaudible recording |
| Trying live demo | Things break |
| Cutting it close on Q&A skill | If at a real conf, prepare 3 likely questions |
| Hiding the recording | Defeats the point |

### ❓ Quiz

1. What goes in minute 6-10 of the talk?
2. Why avoid live coding?
3. What's the closing "lesson for testers" line?

✅ **Checkpoint:** talk recorded, uploaded, embedded on portfolio → Module 4.

---

## Module 4 — Open-Source Contribution (~5 h)

> 🎥 *Video module — recommended length: 18 min*

### 🪝 The hook

One merged PR to a credible eval / agent project = strong signal. It
proves: you can navigate someone else's codebase, write production-style
code, communicate in PR reviews, follow contribution norms. These are
exactly the skills hiring managers can't test in an interview.

### 🧠 The 60-second answer — five repos with welcoming first-time PRs

| Repo | Good first PR areas |
|---|---|
| **Inspect AI** (UK AISI) | New scorer, new dataset adapter, docs |
| **promptfoo** | New assertion type, plugin, model adapter |
| **smolagents** | New tool, doc improvement, example |
| **garak** (NVIDIA) | New probe, scorer, fix existing probe |
| **OpenHands** | Eval task adapter, doc, runner integration |

Aim for **a small but real PR**: bug fix, doc-with-test, or new
adapter for something you already used in the bootcamp.

### 🧠 Deep dive — finding a good first issue

1. Filter issues by `good first issue` / `help wanted` labels.
2. Look for issues older than 14 days (less competition; less likely
   to be claimed).
3. Check the contribution guide — many projects require an issue claim
   before PR.
4. Comment on the issue claiming it; wait for maintainer ack before
   doing significant work.
5. Submit a minimal PR first; iterate based on review.

### 🧪 LAB 4.1 — Make one merged contribution

Required:
- One PR opened against one of the 5 repos above (or equivalent)
- PR title follows project conventions
- PR description includes: motivation, what changed, how tested
- You responded to review feedback within 48 hours

Target merged-by-end-of-Phase-7. If not merged: at minimum, "approved,
awaiting maintainer merge" — link from portfolio.

### 🧪 LAB 4.2 — Stretch: add a benchmark task or scorer

Suggested: contribute a small benchmark or scorer to `promptfoo` or
`Inspect AI` that captures something from your bootcamp work (e.g., a
"detect refusal" scorer or an "adversarial caveman prompt" dataset).

This explicitly bridges what you built privately to the broader OSS
ecosystem.

### 🐛 Common mistakes in Module 4

| Mistake | What goes wrong |
|---|---|
| Massive first PR | Won't get reviewed |
| No tests | Auto-rejected |
| Drive-by typo PRs | Looks like padding; not impressive |
| Ignoring CI failures | Looks careless |
| Slow response to review | Maintainer moves on |
| Adding feature not asked for | Out of scope; rejected |

### ❓ Quiz

1. Why is a merged OSS PR a strong signal to hiring managers?
2. Name 5 repos with welcoming first-time PRs.
3. What's the right *size* for a first contribution?
4. What's the etiquette before doing significant work on an issue?

✅ **Checkpoint:** labs 4.1 (PR open) and ideally 4.2 → Module 5.

---

## Module 5 — Resume Positioning (~2 h)

> 🎥 *Video module — recommended length: 15 min*

### 🪝 The hook

A QA-titled resume gets filtered out of AI-eval JD pipelines by
recruiters and ATSes alike. You need to **reposition** without lying.

### 🧠 The 60-second answer — three resume changes that 5x your callbacks

| Change | Before | After |
|---|---|---|
| **Headline title** | "QA Engineer" | "AI Quality / Evaluation Engineer (ex-QA Automation)" |
| **Top bullet** | "Wrote Selenium tests for X" | "Built evaluation harness measuring LLM agents across 60 tasks × 3 models with effect-size reporting and CI gates" |
| **Section: AI Eval Projects** | (missing) | 3-4 bullets with metrics from this bootcamp |

You're not denying QA experience — you're foregrounding the new work.

### 🧠 Deep dive — bullet anatomy

Every bullet:

> **[Verb]** + **[scope]** + **[method]** + **[outcome with number]**

❌ "Tested AI agents"
✅ "Designed and ran 60-task eval harness comparing 2 prompt strategies across 3 models; identified 38% token reduction (p<0.001) with no measurable quality loss"

❌ "Improved test coverage"
✅ "Added drift detection that caught silent model snapshot upgrade 4 days before users reported quality drop"

### 🎥 DEMO — the AI Eval Projects section

```markdown
## AI Evaluation Projects

**Caveman / Copilot CLI Eval Harness** (2026) — github.com/YOU/agent-harness
- Built reproducible 6-layer harness measuring 2 prompt arms × 3 models
  × 60 tasks × 3 seeds. Published findings as research-style report.
- Identified 38% token cost reduction with no quality regression on
  5 of 6 task categories; recommended targeted rollout.
- Operates production-style: nightly canary, 3-tier drift detection,
  weekly adversarial suite, public Streamlit dashboard.

**Judge Agent v1** (2026) — github.com/YOU/agent-harness/blob/main/src/.../judge.py
- Implemented rubric-bound, evidence-citing, pairwise-comparison judge.
- Calibrated to 87% agreement with 30 human-labeled cases.
- Integrated into harness; replaced ad-hoc LLM-as-judge scorer.

**Open-source: [Inspect AI / promptfoo / smolagents]** — PR link
- Contributed [new scorer / new task / fix] to [project]. Merged 2026.
```

### 🧪 LAB 5.1 — Rewrite your resume

1. Update headline title.
2. Reposition top 3 bullets toward eval / AI / agent work.
3. Add the **AI Evaluation Projects** section above with your actual numbers.
4. Keep the rest of your QA history but trim — 1 line per role from
   3+ years ago.
5. Run through Jobscan or similar for ATS-keyword match against 3 real
   AI-eval JDs.

Save as `resume.pdf`. Link from portfolio.

### 🐛 Common mistakes in Module 5

| Mistake | What goes wrong |
|---|---|
| "AI engineer" with no AI work | Resume gets ignored at deeper screens |
| Burying eval work in 5th bullet | Recruiters skim top of page |
| No metrics anywhere | Forgettable |
| Generic verbs ("Worked on...") | Filtered out by ATS |
| 3 pages of QA history | Looks dated |
| Pasting your portfolio HTML in | Recruiters want PDF too |

### ❓ Quiz

1. What 3 changes 5x callbacks?
2. Bullet anatomy: 4 components?
3. Why not just call yourself "AI Engineer"?

✅ **Checkpoint:** lab 5.1 done; resume.pdf live on portfolio → Module 6.

---

## Module 6 — Interview Prep (~3 h)

> 🎥 *Video module — recommended length: 25 min*

### 🪝 The hook

The interview loop for AI-eval / quality-eng roles typically has 3
phases. Each tests a different thing. Prep specifically for each.

### 🧠 The 60-second answer — the three interview phases

| Phase | What's tested | What to prep |
|---|---|---|
| **1. Recruiter screen** | Title / background fit | 30-sec story; salary expectation; visa/loc |
| **2. Hiring-manager call** | Depth on one project | Defend one case study end-to-end |
| **3. Technical loop** | System design + coding + eval-specific | See below |

The technical loop varies by company but typically includes:
- **System design**: "Design an evaluation system for our LLM product"
- **Take-home or pairing**: "Write an eval for this task" (often via promptfoo / inspect)
- **Behavioral**: "Tell me about a time the data surprised you"
- **Sometimes**: coding round (Python, leetcode-light)

### 🧠 Deep dive — the killer system design question

> "Design an eval system for [our agent product]. Walk me through how
> you'd build it from scratch."

This is your Phase 5 capstone. Practice answering this in 30 minutes.

Structure your answer in the same 6 layers from Phase 5:

1. **Tasks**: how do you pick them, where do they come from, how do
   they evolve over time
2. **Driver**: how you talk to the system under test; multiple
   strategies for different SUTs
3. **Trace capture**: what you record, why, privacy considerations
4. **Scorers**: combination of rule-based + LLM-as-judge + human
   review; calibration; pairwise vs absolute
5. **Orchestrator**: budget, parallelism, retries, reproducibility
6. **Reporting**: dashboards, alerts, drift detection, escalation

Cover these and you've shown you've actually built one. Most candidates
flail because they've only used promptfoo / inspect; they've never
operated.

### 🎥 DEMO — defending your case study under hostile questioning

Practice these:

**Q**: "How do you know your numbers aren't just noise?"
**A**: "Three things. First, 3 seeds per cell ×N=60 tasks gave N=180
per arm. Power analysis showed adequate for d=0.3. Second, I reported
Cohen's d alongside p-values to keep effect size separate from
significance. Third, my judge has self-consistency of 92% measured on
a separate 20-case set."

**Q**: "Why didn't you A/B test in production?"
**A**: "I wanted a controlled, reproducible measurement before subjecting
real users. Once we have a signal worth ship-testing, a canary like
the one in my Phase 6 module routes 10% of users to the new version
and monitors live metrics for 24-48 hours before ramp."

**Q**: "Your judge is also an LLM. How do you trust it?"
**A**: "I don't trust it in isolation. I calibrated against 30 human
labels — 87% agreement — and I use pairwise mode to remove absolute-
scale drift. For high-stakes decisions, the judge flags; a human
confirms."

**Q**: "How did you choose the tasks?"
**A**: "Triangulated three sources: real user logs, public benchmarks
in our domain (SWE-bench tasks for code generation), and adversarial
cases I hand-designed. Dataset is versioned with a hash logged on
every run."

Practice these out loud. Get a friend to ask the hostile follow-ups.

### 🧪 LAB 6.1 — System design practice

Sit down, set a 30-minute timer, write out your full eval-system design
on paper or whiteboard. No notes. Cover all 6 layers. Time-box yourself.

Repeat with 3 different products as targets:
1. A coding agent like Copilot
2. A customer support chatbot
3. A search/RAG product

Each forces different trade-offs. Notice them.

### 🧪 LAB 6.2 — Mock interview

Find a friend / community / Pramp partner. Do at least:
- 1 system design interview (45 min)
- 1 behavioral round (30 min)
- 1 take-home review (you walk through your harness)

Record your audio (if comfortable). Review for: filler words,
back-tracking, hand-waving on numbers.

### 🐛 Common mistakes in Module 6

| Mistake | Symptom |
|---|---|
| No specific war story | "Talk about a time..." → goes blank |
| Over-rehearsed answers | Sounds robotic |
| Wing it on system design | Misses 2-3 of the 6 layers |
| Numbers from memory wrong | Loses credibility |
| Can't draw a diagram | Long ramble |
| No questions for interviewer | Looks uncurious |

### ❓ Quiz

1. Three interview phases, what each tests?
2. Six layers of the system-design answer?
3. How do you defend "your judge is also an LLM"?
4. Name 3 questions you'd ask the interviewer at the end.

✅ **Checkpoint:** labs 6.1 + 6.2 done → Module 7.

---

## Module 7 — Networking & Community (~1 h)

> 🎥 *Video module — recommended length: 10 min*

### 🪝 The hook

70% of senior hires come through networks. AI-eval is small enough
(~few thousand people globally) that you can know a meaningful slice
of it within a few months.

### 🧠 The 60-second answer — where the AI-eval community actually is

| Space | Why join | Etiquette |
|---|---|---|
| **EleutherAI Discord** | Research-leaning; high signal | Lurk first, ask thoughtful questions |
| **Latent Space Discord** | Practitioner-heavy | Active; post when you ship |
| **r/LocalLLaMA** | Hands-on hackers | Demo > talk |
| **Hugging Face forums** | Library-specific | Solve other people's problems |
| **AI Safety / Eval slacks** | Recruitable people | High bar; lurk |
| **X / Twitter** | Real-time scene | Engage in replies; don't grandstand |
| **Local meetups** | In-person; underrated | Show up 3 times; you're a regular |

Pick **2-3 spaces** and be active. Not 8.

### 🧠 Deep dive — what to actually post / share

The pattern that works:
1. Publish your bootcamp work (portfolio, case studies, talk)
2. Reply to people doing related work with a specific, technical comment
3. Boost others' work with a comment that adds context, not just RT/LGTM
4. Share lessons-learned as short threads (not full posts) — "5 things
   I learned shipping an LLM eval harness"

What to **not** do:
- Cold DM hiring managers with "looking for opportunities"
- "I'm pivoting into AI! Open to learning!" (everyone is)
- Generic motivational posts about AI

### 🧪 LAB 7.1 — Network activation

In one sitting:
1. Pick 2 Discord/Slack communities; join.
2. Pick 10 people to follow on X/LinkedIn (mix: researchers, eng leads,
   eval-focused practitioners). Engage thoughtfully with 1 post each.
3. Pick 1 meetup within 30 days; commit to attending.
4. Optional: write one short ~300-word LinkedIn post announcing your
   bootcamp portfolio. (Pin to profile.)

### 🐛 Common mistakes in Module 7

| Mistake | What happens |
|---|---|
| Join 8 communities, lurk in all | No depth in any |
| Promote without engaging | Mute / unfollow |
| Cold DM the famous people | Ignored |
| Engagement-farming threads | Cringe; counterproductive |
| Doomerism / hot takes | Burn bridges |

### ❓ Quiz

1. Roughly what % of senior hires come through networks?
2. How many spaces should you be active in?
3. What's the pattern of posting that works?

✅ **Checkpoint:** lab 7.1 done → Module 8.

---

## Module 8 — Salary Negotiation (~1 h)

> 🎥 *Video module — recommended length: 12 min*

### 🪝 The hook

AI-eng compensation bands run **20-50% above** classical-QA bands at
the same level in the same company. Most QA pivoters accept the QA
band offer because they were primed for it. **Don't.**

### 🧠 The 60-second answer — five facts about AI-eng negotiation

1. **Bands are wider.** Spread within a level is often $80K-$150K, not
   $10K. Negotiation matters more.
2. **Equity is the lever.** Base may be capped; equity refresh / sign-on
   stock is usually the real lift point.
3. **Competing offers are the leverage.** Even an early-stage interview
   at a comparable company is information you can share.
4. **Title matters.** "Sr AI Eval Engineer" caps higher than "QA
   Engineer III" even at the same band.
5. **Recruiters expect a counter.** Accepting the first offer signals
   either desperation or naïveté.

### 🧠 Deep dive — the levels.fyi method

Before any offer arrives:

1. Check **levels.fyi** for the company + level. Note p50, p75, p90.
2. Check **Glassdoor / Blind** for sentiment + recent offers.
3. Build a target: aim for p75 in your stated range.
4. State your range as: "I'm targeting [target] but excited to discuss
   the full comp picture including equity."

### 🧠 Deep dive — the counter script

```
Hi [recruiter],

Thanks for the offer. I'm excited about [team / scope / mission].

Based on the market data I've gathered for [role / level], the comp I
was targeting is in the [low] - [high] range, weighted toward [base /
equity] depending on the company's structure.

Could you share what flexibility exists on [base / sign-on / equity]?
Specifically, I'd love to understand:
- The band for this level
- Equity refresh policy
- Sign-on bonus options

Happy to discuss live.
```

This stays warm, anchors high, asks for specific levers. Use it.

### 🧪 LAB 8.1 — Build your salary research doc

In a private doc:
1. List 5 target companies.
2. For each: levels.fyi p50, p75, p90 for your target level.
3. Your floor (will accept), target (would accept happily), aspirational
   (would say yes immediately).
4. Note which companies have public bands (legal requirement in NY,
   CA, etc.).
5. Save as `salary-research.md` (private, not on portfolio).

Refer to it during every recruiter call.

### 🐛 Common mistakes in Module 8

| Mistake | What happens |
|---|---|
| Stating a number first | You anchor low |
| Accepting first offer | Leave $20-50K on table |
| No counter | Recruiters expect; you look junior |
| Negotiating base only | Equity is bigger lever |
| Negotiating after signing | Too late |
| Lying about competing offers | Sometimes verified; always risky |

### ❓ Quiz

1. Five facts about AI-eng negotiation?
2. What's the levels.fyi research order?
3. Why counter via "what's the flexibility" rather than "I want $X"?
4. Why is equity often the bigger lever than base?

✅ **Checkpoint:** lab 8.1 done → capstone.

---

## Module 9 — Your Weekly Intake & Where You Get Hired (~1.5h)

> 🎥 *Video module — recommended length: 14 min*

### 🪝 The hook

Six weeks after the bootcamp ends, the field has moved. A new agent benchmark drops. The eval framework you learned ships a breaking v2. A foundation lab publishes a judging method that quietly makes your favorite metric look naive. None of this reaches you, because your "staying current" plan was *vibes* — open Twitter, feel behind, close Twitter.

Meanwhile the person who got the eval-harness role you wanted did one boring thing you didn't: they kept a 20-minute weekly intake habit, wrote a monthly note on what changed, and then *posted* their capstone writeup somewhere a hiring manager reads. They didn't network harder. They built a small, repeatable pipe for signal-in and a single act of signal-out. This module is that pipe.

### 🧠 The 60-second answer

Staying employable in eval/harness work is two loops, both small enough to actually sustain:

| Loop | Cadence | Output | Why it works |
|---|---|---|---|
| **Intake** | 20 min / week | a few saved links + a one-line note | high-signal sources beat the firehose; consistency beats volume |
| **Delta log** | 30 min / month | one "eval landscape delta" note | forces *synthesis*, not just collection; becomes a writing portfolio |
| **Signal-out** | once per quarter | a CFP, lightning talk, or community post | this is the step that converts learning into *offers* |

```
  SUBSCRIBE (small, curated)      POLL (maintained index)
        │                                │
        ▼                                ▼
   weekly 20-min intake  ──►  monthly landscape-delta note  ──►  quarterly signal-out
   (Latent Space, Inter-       ("what changed, what I'll        (CFP / lightning talk /
    connects, MLOps Comm.,      test next, what's hype")         community writeup of
    jxnl, awesome-evals)                                          your caveman capstone)
```

The trap is treating intake as the whole job. Intake with no output makes you well-read and invisible. The delta log is what makes intake *cumulative*, and the signal-out is what makes you *findable*. Three sources, one note, one post — that's the entire system.

### 💡 Why this matters (for a QA / harness engineer)

You already know how to do this. It's the same discipline as test maintenance, pointed at the field instead of a codebase.

| Test-automation instinct | Career-intake equivalent |
|---|---|
| You don't re-run the *whole* suite by hand — you watch CI signal | You don't read all of AI Twitter — you poll a curated source set |
| Flaky-test triage: is this real or noise? | New-benchmark triage: does this change how I'd eval, or is it a press release? |
| A regression isn't real until it's *written down* in the tracker | A field change isn't yours until it's in your delta note |
| Green suite nobody sees ships nothing | A capstone nobody reads gets you no offers |
| You pin dependency versions to detect drift | You date your delta notes to detect *your own* drift |

For the **capstone** — the "caveman" token-compressor you've been testing against Copilot CLI — this module is where it stops being a private repo and starts being a hiring asset. Your weekly intake tells you *which new eval method to point at caveman next* (a fresh judging technique, a new compression benchmark). Your delta log records that decision. Your signal-out is a writeup titled something like *"How I built an eval harness for an LLM token-compressor and what broke"* — which is exactly the artifact an eval-tooling company wants to see before they interview you.

### 🎥 DEMO — The 20-minute weekly intake routine

A repeatable ritual you run once a week, same slot, timer on. The goal is *triage speed*, not completeness. You are a tester scanning a build log, not a scholar.

**One-time setup (~15 min, do it once):** wire your sources into one place so intake is "open one tab," not "remember five bookmarks." Pick a reader — an RSS app (NetNewsWire, Feedly, Inoreport) or just an email folder. The newsletters arrive by email; the index you poll by hand.

```
# RSS feeds to add (newsletters / blogs — most Substacks expose /feed)
https://www.latent.space/feed
https://www.interconnects.ai/feed
https://jxnl.co/feed.xml          # verify exact path in your reader; jxnl.co/writing/ is the index
# MLOps Community — subscribe via https://home.mlops.community/ (newsletter + Slack + events)
# awesome-evals — not a feed; poll the repo's commit history instead:
https://github.com/benchflow-ai/awesome-evals/commits/main
```

> Note: the curriculum already has you subscribed to **Eugene Yan**, **Hamel Husain**, and **Shreya Shankar** from earlier phases — keep those. This module *adds* the breadth layer (field/market signal) on top of that depth layer (eval craft).

**The weekly 20 minutes, timeboxed:**

| Min | Step | What you actually do |
|---|---|---|
| 0–8 | **Skim** the week's newsletter items | Read headlines + first paragraph only. Star anything that names a new benchmark, eval method, tool release, or hiring/market signal. |
| 8–14 | **Poll the index** | Open the awesome-evals commits page. New entries since last week = the maintainer already vetted it. Open 1–2 that touch your domain (agents, LLM-as-judge, compression). |
| 14–18 | **Capture, don't read** | Drop starred links into a running `intake.md` with a 5-word why. You are *not* reading deeply now — capture is the job. |
| 18–20 | **Pick ONE** | Choose the single most relevant item and write a one-sentence "I should test/try this against caveman because ___." That sentence seeds next month's delta note. |

Template note you append to each week (keep it in your repo):

```markdown
## Intake — week of 2026-06-22
- [ ] Latent Space: <title> — <5-word why> — <url>
- [ ] Interconnects: <title> — <why> — <url>
- [ ] awesome-evals new entry: <tool/benchmark> — <why> — <url>
- ONE thing to act on: "Try <X> against caveman because <reason>."
```

That's it. Don't let it grow. The moment intake takes 45 minutes, it's the chore you'll skip in three weeks.

### 🧠 Deep dive — where eval / agent-harness roles actually get filled

Job boards are the *last* place these roles surface, and often they never do — they're filled from the practitioner channels before HR writes a posting. Know the actual watering holes:

| Channel | What it is | Why roles flow through it |
|---|---|---|
| **AI Engineer events** (the AI Engineer World's Fair / Summit, swyx's ecosystem) | conferences + talk archive + community | speakers and attendees *are* the hiring pool; a good talk is a job interview in public |
| **Foundation labs** (eval / safety / alignment teams) | Anthropic, OpenAI, Google DeepMind, etc. | they hire "evals engineers" explicitly; harness + measurement rigor is the exact skill |
| **Eval-tooling companies** | makers of eval frameworks, observability, judging platforms (Braintrust, LangSmith, Inspect's orbit, promptfoo's, etc.) | they need people who can *build harnesses*, not just use them — your capstone is the portfolio |
| **MLOps Community** | newsletter + large Slack + meetups | eval/LLMOps roles get posted in-channel and via warm intros before they hit a board |
| **Practitioner orbits** | jxnl's RAG/evals consulting world, Latent Space Discord | the people writing the eval blogs are the ones getting asked "know anyone who can do this?" |

The pattern: **you don't apply, you get pulled.** And you only get pulled if you've left a visible trace — a talk, a writeup, a useful comment thread. Which is the whole point of the signal-out loop.

### 🧪 LAB 9.1 — Build the pipe, write the first delta, draft the signal-out (~50 min)

Three deliverables, all committed to your learner repo. This is a lighter lab — the value is in *starting* the habits, not perfecting them.

1. **Subscribe to the set (~10 min).** Add to your reader: Latent Space, Interconnects, MLOps Community, Jason Liu (jxnl), and bookmark the awesome-evals commits page. Keep your existing Eugene Yan / Hamel / Shreya subscriptions. Commit an `intake_sources.md` listing each source + one line on *why it's in your set* (and what you'd cut if it goes low-signal).

2. **Write your first monthly landscape-delta note (~25 min).** Create `landscape_delta/2026-06.md`. Run one pass of the weekly routine *now* to seed it, then write — in your own words, max one page:
   - **What changed** this month in eval/agent-harness land (2–4 bullets: a benchmark, a tool release, a method).
   - **What I'll test next** against the caveman capstone, and why.
   - **What's hype** — one thing everyone's excited about that you're *not* convinced changes how you'd eval. (Skepticism is signal; it's what makes the note worth reading.)

3. **Draft ONE signal-out (~15 min).** Pick a lane and write the draft — not publish, just draft, committed as `signal_out_draft.md`:
   - **CFP / lightning-talk abstract** (~150 words): a tight pitch for a 5–10 min talk on your caveman eval harness — the problem, what you measured, the one surprising result. Title it like a talk, not a paper.
   - **OR a community post** (~200 words): a writeup of your capstone aimed at the MLOps Community Slack or a Latent Space thread — what you built, one concrete number, and a question that invites replies.

```bash
git add intake_sources.md landscape_delta/2026-06.md signal_out_draft.md
git commit -m "Module 9: weekly intake set, first landscape-delta note, signal-out draft"
```

**Deliverable:** three files. A stranger reading them should see a working intake habit, one synthesized opinion about the field, and a ready-to-send pitch about your own work.

### 🐛 Common mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Subscribing to everything | 40 unread newsletters; you read none | Cap at ~6–8 sources. If one goes 3 weeks low-signal, cut it. Curation is the skill. |
| Intake with no output | Lots of saved links, zero writing, still invisible | The delta note is mandatory, not optional. Collection without synthesis is hoarding. |
| Reading deeply during the 20-min slot | One article eats the whole session; sources unscanned | Capture now, read later. The weekly slot is triage, not study hall. |
| "I'll post when it's polished" | Capstone writeup sits in drafts for six months | Ship the draft. A B+ post that exists beats an A+ post that doesn't. Signal-out > polish. |
| Treating job boards as the channel | Endlessly scrolling listings, no replies | Roles get filled in communities/talks first. Be *in* the channel, leave a trace. |
| Letting the delta note become a link dump | Note is 30 bullets, no opinion | A delta note needs a *take*: what changed, what you'll do, what's hype. Opinion is the product. |

### ❓ Quiz

1. Why is the monthly landscape-delta note the load-bearing part of the system, not the weekly intake? *(Intake without synthesis is hoarding — the delta note forces you to form an opinion, makes intake cumulative, and doubles as a writing portfolio. Collection alone leaves you well-read and invisible.)*
2. During the 20-minute weekly slot, you find a fascinating long article. What do you do? *(Capture the link with a 5-word why and move on — the slot is triage, not deep reading. Read it later. Deep-reading mid-slot blows the timebox and starves the other sources.)*
3. Name two channels where eval/agent-harness roles get filled *before* they hit a job board. *(Any two of: AI Engineer events/talks, foundation-lab eval teams, eval-tooling companies, MLOps Community Slack, practitioner orbits like jxnl's or the Latent Space Discord.)*
4. This module's source set adds a *breadth* layer on top of an existing *depth* layer from earlier phases. Who's the depth layer? *(Eugene Yan, Hamel Husain, Shreya Shankar — eval craft. The new sources add field/market/tooling breadth.)*
5. Why does the signal-out step matter more than reading one more newsletter? *(It's the only step that converts learning into offers — you get pulled into roles by leaving a visible trace, not by being well-read in private.)*

### 📚 Resources

- [Latent Space](https://www.latent.space/) — swyx & Alessio's AI-engineering podcast/newsletter; your single best feed for *what the field is building* and the AI Engineer event ecosystem where talks turn into jobs.
- [Interconnects — Nathan Lambert](https://www.interconnects.ai/) — frontier-lab and open-model analysis "minus the hype"; this is your signal for *how the labs think about evaluation and capabilities*.
- [MLOps Community](https://home.mlops.community/) — newsletter + large Slack + meetups; the channel where LLMOps/eval roles get posted and warm-introed before a board ever sees them.
- [Jason Liu (jxnl) — Writing](https://jxnl.co/writing/) — RAG, evals, and consulting writeups from someone hired *because* of his public writing; a working model of the signal-out loop you're building.
- [awesome-evals (benchflow-ai)](https://github.com/benchflow-ai/awesome-evals) — a maintained, annotated index of eval tools/benchmarks/methods; poll its commit history weekly instead of trying to follow every release yourself.

### ✅ Checkpoint

**Module 9 complete when:** you have committed three files to your repo — `intake_sources.md` (your curated subscription set with a why per source), `landscape_delta/2026-06.md` (your first one-page delta note with a "what changed / what I'll test next / what's hype" structure), and `signal_out_draft.md` (a ready-to-send CFP abstract or community post about your caveman capstone).

---

## 🏆 Capstone — Portfolio Launch + 5 Targeted Applications (~1 h)

### Goal

Combine everything into a 7-day shippable plan. By day 7 you have:
- Live portfolio with 3 case studies + recorded talk
- 1 OSS PR open
- Updated resume + LinkedIn
- 5 targeted applications submitted

### Day-by-day plan

| Day | Action |
|---|---|
| 1 | Deploy portfolio site; finish case-study #1 |
| 2 | Finish case studies #2 + #3 |
| 3 | Record talk; upload; embed |
| 4 | Submit OSS PR; rewrite resume |
| 5 | Update LinkedIn; join 2 communities; post 1 short announcement |
| 6 | Build salary-research doc; mock interview |
| 7 | Submit 5 applications using the targeting checklist below |

### The 5 applications — targeting checklist

Each application:
- Job title clearly maps to AI-eval / AI-quality / eval engineer / agent QA
- You can name a specific reason this company / team interests you
- Your resume bullets match ≥4 keywords from the JD
- Cover letter (or note) opens with your headline metric
- Application includes portfolio URL
- You set a 7-day follow-up reminder if no response

#### Where these jobs live

> ⚠️ **Do not treat any company list in a curriculum as current — including this one.**
> This section was last checked **2026-07**. In the eighteen months before that, an
> earlier version of this list had already rotted: it named a company that had wound
> down, listed a rebranded company under its old name, listed its acquirer separately
> as if they were competitors, and named a lab that had been absorbed years earlier.
> Nothing about that is unusual for this market. **Categories are durable; company
> names are not.** Learn the categories, then generate the names yourself — the
> refresh recipe below takes ten minutes and is always more accurate than this page.

Five buckets hire harness/eval people. The bucket tells you what they'll interview
you on — which is the part worth memorising:

| Bucket | Who they are | What they'll press you on |
|---|---|---|
| **Frontier labs — eval & safety teams** | The handful of orgs training frontier models (Anthropic, OpenAI, Google DeepMind, Meta, and the current challengers) | Methodology depth. Expect "why is your control length-matched?" and "what's your minimum detectable effect?" Your Phase 5 limitations section is the artifact. |
| **Eval / observability tooling vendors** | The companies whose *product* is the harness — tracing, judging, datasets, regression gates | They need people who **build** harnesses, not use them. Your Phase 4 driver package and Phase 5 layering are the portfolio. |
| **AI dev-tool companies** | Coding agents, IDEs, code review, autocomplete | Agent trajectory quality and cost-per-task. This is literally your capstone: measuring an agent CLI. Nearest-fit bucket for a classical QA background. |
| **Big-tech applied AI groups** | Product orgs shipping LLM features at scale | Drift, regression gates, CI integration, governance. Phase 6 is the artifact. |
| **Safety / evaluation institutes** | Government and non-profit evaluators (e.g. the UK's **AI Security Institute** — renamed from AI *Safety* Institute in 2025; METR; Apollo Research) | Adversarial rigor and honest reporting. Phase 6 M9–M10 and Phase 7 M9 are the artifacts. |

#### The refresh recipe (do this instead of trusting the table)

Ten minutes, and it produces a *current* list targeted at you:

1. **Follow the tools you used.** You built on Inspect AI, promptfoo, and an MCP server.
   Open each project's contributor graph and see who pays those contributors. People who
   fund eval tooling hire eval engineers.
2. **Read the eval papers from the last quarter** and check the author affiliations.
   Whoever is publishing evals is staffing evals.
3. **Search the title, not the company** — the title is unstable too, so search several:
   `Evals Engineer`, `AI Quality Engineer`, `Applied AI — Evaluation`, `Member of
   Technical Staff, Evals`, `Research Engineer, Evaluation`, `Agent Reliability`.
   "AI QA Engineer" is the *least* common phrasing for this work.
4. **Watch the acquisition churn.** In this market the dev-tool bucket consolidates
   constantly — a company on any list may since have been renamed, acquired, or wound
   down, and its team is now hiring somewhere else under a new banner. Being able to
   say "I know your team came over from X" is a genuine signal in an interview.
5. **Check who is *citing* the benchmarks you know.** If a company's engineering blog
   discusses trajectory scoring or judge calibration, they have this problem in-house.

Every one of these sources refreshes itself. This page does not.

### Capstone grading rubric

| Item | Points |
|---|---|
| Portfolio site live with required sections | 15 |
| 3 case studies published, each STAR-Q, each with metrics | 20 |
| Recorded talk uploaded and embedded | 10 |
| OSS PR submitted (merged is bonus) | 15 |
| Resume rewritten, ATS-scanned ≥80% match on 3 JDs | 10 |
| LinkedIn updated with headline + featured | 5 |
| Salary research doc with 5 companies × 3 percentiles | 5 |
| 5 targeted applications submitted (with portfolio link) | 15 |
| Mock interview completed | 5 |
| **Total** | **100** |

**Passing score: 80.**

---

## 📚 Resources

### Portfolio inspiration
- **Eugene Yan** — https://eugeneyan.com (eval/ML)
- **Hamel Husain** — https://hamel.dev (LLM evals)
- **Shreya Shankar** — https://www.sh-reya.com (ML eval research)
- **Simon Willison** — https://simonwillison.net (frequent shipping)

### Writing
- **Julian Shapiro's writing guide** — https://www.julian.com/guide/write/intro
- **Hamel's "What we've learned from a year of building with LLMs"** — https://applied-llms.org

### Resume / interview
- **levels.fyi** — comp data
- **Pramp** — free mock interviews
- **Triplebyte's Engineer Interview Guide**
- **"Cracking the AI Engineering Interview"** — search recent threads on Hacker News

### Job boards (AI-specific)
- **AI Eval / Safety Jobs (curated)** — https://aisafety.training/jobs (varies)
- **80,000 Hours job board**
- **LinkedIn — search "Evaluation Engineer" / "LLM Quality"**

### Negotiation
- **levels.fyi salary negotiation guide**
- **Patrick McKenzie — "Salary Negotiation"** — https://www.kalzumeus.com/2012/01/23/salary-negotiation/

---

## 🐛 Phase 8 Pitfalls Master List

| Pitfall | Module |
|---|---|
| Elaborate portfolio nobody reads | 1 |
| Vague case-study metrics | 2 |
| Hiding failure stories | 2 |
| Long talk nobody finishes | 3 |
| Massive first OSS PR | 4 |
| QA-titled resume | 5 |
| No system-design preparation | 6 |
| Lurking in too many communities | 7 |
| Accepting first offer | 8 |
| No salary research before negotiating | 8 |

---

## ✅ Phase Completion Checklist

- [ ] Portfolio URL live with headline metric, 3 case studies, talk, resume PDF
- [ ] 3 case studies follow STAR-Q with ≥1 honest "what didn't work" each
- [ ] Recorded talk uploaded and embedded
- [ ] OSS PR open (merged ideal)
- [ ] Resume rewritten; ATS-scanned ≥80% on target JDs
- [ ] LinkedIn updated; featured section has portfolio + talk
- [ ] Active in 2-3 communities; ≥1 substantive comment per week
- [ ] Salary research doc complete for 5 target companies
- [ ] Mock interview done; system design practiced 3x
- [ ] 5 targeted applications submitted
- [ ] I have a repeatable weekly intake routine and drafted a CFP abstract or community post about my capstone

All yes? → 🎓 **You've completed the QA AI Harness/Eval Engineer bootcamp.**

---

## 👨‍🏫 Instructor Notes

### Pacing for a 2-week cohort

- **Week 1:** Modules 1-4 (artifacts). Heavy production; light theory.
- **Week 2:** Modules 5-8 (positioning) + capstone (applications go out).

### Common blockers

| Blocker | Module | Unblock |
|---|---|---|
| Perfectionism on portfolio | 1 | "Done is better than perfect" — set a 3hr cap |
| Case-study writer's block | 2 | Use the exact STAR-Q template above; fill in the blanks |
| Mic / recording quality | 3 | OBS + USB mic; one practice take |
| Can't find OSS task | 4 | Pick the smallest issue; comment to claim |
| Resume too long | 5 | 2 pages max; cut anything before 5 years ago |
| System design freeze | 6 | Drill the 6 layers daily for a week |

### Holistic instructor advice

This phase is where momentum often dies — students confuse "more
polishing" with "more progress." The capstone's day-by-day plan exists
to break that. **Ship by day 7. Iterate after applications are out.**

The single most predictive activity for landing the first AI-eval role
is **shipping the portfolio + applying**. Not more learning. Not more
projects. The 5 applications by day 7 are the bottleneck.

---

# 🎓 Bootcamp Completion

You started with: "I'm a QA tester wanting to move into AI."

You finished with:
- A production-grade evaluation harness for LLM agents
- 9 phases · ~335 total hours of structured work
- Real artifacts: working code, public dashboard, 3 case studies, talk
- OSS contribution
- A job-search-ready presence

### Where to go next

Pick **one** depending on goal:

1. **Land the job** → Daily: 30 min applications + 1 hour learning
   recent paper / repo. Until offer.
2. **Go deep on safety / red-teaming** → Read METR's blog top to bottom;
   join Apollo's eval reading group.
3. **Go deep on the research side** → Apply to AI safety fellowships
   (MATS, ARENA, SPAR).
4. **Build your own eval product** → Talk to 10 AI-product teams; find
   the most-stuck team's eval problem; build for them.
5. **Teach others** → Open-source this curriculum; run a cohort; teach
   live; recordings become your best portfolio asset.

### Sustaining the habit

After bootcamp, keep this weekly schedule:

- **Monday:** read 1 paper or post from your reading list
- **Wednesday:** 30-min OSS contribution or harness update
- **Friday:** post one substantive comment in a community
- **Sunday:** check levels.fyi / job board; apply if a great match
- **Once a quarter:** refresh portfolio with a new case study

This is sustainable. It compounds.

---

**🎬 Final word:**
The field of AI testing is being invented as you read this. The people
who'll define it in 2-5 years are the people building real systems and
writing publicly about it today. You're now one of them.

Go ship.

— Your curriculum
