# 🧪 QA AI Harness Bootcamp

> **A hands-on bootcamp for becoming a QA engineer who can build test harnesses for AI / LLM / agent systems.** Designed for self-study, video teaching, or cohort delivery.

---

## 👋 Welcome

You're going to learn how to test AI systems the way test-automation engineers test web apps — except the system under test makes things up, costs money per click, and can change its behavior overnight.

By the end of this bootcamp, you'll have:

- **Mastered an agentic toolchain** — Claude Code (skills, sub-agents, memory, MCP, hooks, headless/SDK) and its peers, so you're 5–10× more productive *and* understand agents from the inside
- **Built a real test harness** for GitHub Copilot CLI
- **Published a public eval dataset** with real statistical rigor
- **Run adversarial tests** — including agent-grade security (indirect injection, exfiltration) — that find genuine vulnerabilities
- **Built an agent from scratch** so you deeply understand what you're testing
- A **portfolio** that gets you hired as an **AI QA / Eval / Agent-Harness Engineer**

You don't need an ML degree. You don't need a GPU. You need a laptop, ~$80–100 in API credits, and the discipline of an automation engineer.

---

## 🎯 Who this is for

### ✅ This bootcamp is for you if…
- You've done test automation (Selenium / Playwright / Cypress / pytest / Jest / Postman / RestAssured / k6)
- You can write a Python or TypeScript function from scratch
- You want to move into AI testing without becoming an ML researcher
- You like the idea of "a tester who builds frameworks" more than "a tester who follows scripts"

### ❌ This bootcamp is NOT for you if…
- You've never written code (start with [Automate the Boring Stuff with Python](https://automatetheboringstuff.com/) first — it's free)
- You want to **build** LLMs (you want ML/AI engineering, not testing)
- You hate measurement, statistics, and writing reports (that's half the job)

### 🤔 In between?
If you're a manual QA who wants to grow into automation **and** AI at the same time, this bootcamp still works — but Phase 0 will take you 4–6 weeks instead of 2–3, because you'll be learning Python alongside it. That's fine.

---

## 🗺️ 9 phases at a glance

```
   ┌──────────────────────────────────────────────────────────────────────┐
   │  PHASE 0  Foundations                              2–3 wks · 26.5h    │
   │  ▸ How LLMs (and reasoning models) actually work, hands-on            │
   ├──────────────────────────────────────────────────────────────────────┤
   │  PHASE 1  Agentic Dev-Tool Mastery                 3–4 wks · 32h      │
   │  ▸ Become AI-native: Claude Code skills, sub-agents, memory, MCP      │
   ├──────────────────────────────────────────────────────────────────────┤
   │  PHASE 2  Manual Eval Craft                        4 wks · 39h        │
   │  ▸ Design evals like an exploratory tester                           │
   ├──────────────────────────────────────────────────────────────────────┤
   │  PHASE 3  Eval Automation                          4 wks · 40h        │
   │  ▸ Wrap evals in a framework, ship into CI; RAG + judge reliability   │
   ├──────────────────────────────────────────────────────────────────────┤
   │  PHASE 4  Driver & Capture                         4–5 wks · 45h      │
   │  ▸ The "WebDriver" of agent testing; MCP contracts; OTel capture      │
   ├──────────────────────────────────────────────────────────────────────┤
   │  PHASE 5  Build a Full Harness  ← CAPSTONE         5 wks · 50h        │
   │  ▸ Test Copilot CLI + caveman; trajectory scoring; ship like an arch. │
   ├──────────────────────────────────────────────────────────────────────┤
   │  PHASE 6  Production Infrastructure                4 wks · 43h        │
   │  ▸ Drift, agent security, MCP security, governance, dashboards        │
   ├──────────────────────────────────────────────────────────────────────┤
   │  PHASE 7  Build to Test                            3–4 wks · 34.5h    │
   │  ▸ Build a tiny agent + adversarial scenarios so you understand it    │
   ├──────────────────────────────────────────────────────────────────────┤
   │  PHASE 8  Portfolio + Job                          2–3 wks · 25.5h    │
   │  ▸ Blog post, OSS PR, resume, interview prep, staying current         │
   └──────────────────────────────────────────────────────────────────────┘

   Total: ~31–40 weeks · ~335 hours
   That's ~10 h/week for 7–9 months, or full-time in ~9 weeks.
```

### Repository structure

```
qa-ai-harness-curriculum/
├── README.md                        ← you are here
├── phase-00-foundations.md          ← start here
├── phase-01-agentic-toolchain.md    ← NEW: master your AI toolchain
├── phase-02-manual-eval-craft.md
├── phase-03-eval-automation.md
├── phase-04-driver-capture.md
├── phase-05-full-harness.md         ← CAPSTONE PROJECT
├── phase-06-production-infra.md
├── phase-07-build-to-test.md
├── phase-08-portfolio-job.md
├── portal/                          ← interactive student portal (React/Vite) — see below
├── starter-code/                    ← per-project scaffolds (skeleton + TODOs)
├── reference-solutions/             ← the finished versions (try the scaffold first)
├── glossary-template.md
└── interview-prep/
```

---

## 🖥️ Run the interactive portal locally

The `portal/` folder is a React/Vite web app that turns this curriculum into a trackable,
interactive experience — progress, a built-in notebook, harness diagrams, a glossary, a
career hub, and one-click **starter-code / reference-solution** downloads per phase.

```bash
cd portal
npm install
npm run dev        # http://localhost:5173   (or: npm run dev -- --port 5180)
```

That's it — open the URL it prints. Your progress is stored locally in the browser (no
server, no account). To serve a production build instead:

```bash
npm run build      # outputs to portal/dist
npm run preview    # serves the built site locally
```

`npm run dev`/`npm run build` first parse the phase markdown and bundle the starter-code
zips automatically, so the portal always reflects the latest curriculum. Full details in
[`portal/README.md`](portal/README.md).

---

## 🧰 What you need before you start

**Hardware**
- Any laptop from the last 5 years (Mac, Linux, Windows + WSL all work)
- 8 GB RAM minimum, 16 GB recommended
- 20 GB free disk space
- Reliable internet

**Software** (we'll install during Phase 0–1)
- Python 3.11+ (we use Python — TypeScript is fine, but most LLM/eval tooling is Python-first)
- Git + a GitHub account
- VS Code (or your preferred editor)
- **Claude Code** (Phase 1 daily driver) — https://code.claude.com/docs
- Docker (Phase 4+)

### Accounts (free signup, paid usage)
- **Anthropic / Claude Code** — https://console.anthropic.com · a Pro/Max plan covers most interactive Claude Code use
- **OpenAI** — https://platform.openai.com (add $20 credit)
- **Google AI Studio** — https://aistudio.google.com (free tier is plenty)
- **GitHub** — for hosting your work and public portfolio
- **Langfuse** (Phase 4+) — free self-hosted or free cloud tier

### Money budget
| Item | Cost | Mandatory? |
|---|---|---|
| Anthropic / Claude Code (Pro or Max) | ~$20/mo | Phase 1+ (or ~$10 API if you prefer headless) |
| OpenAI API credit | $20 to start | Yes |
| Google Gemini | free tier | No |
| GitHub Copilot subscription | $10/mo | Optional (Phase 5 capstone tests it) |
| Domain for portfolio site | $12/yr | Optional (Phase 8) |
| **Total minimum** | **~$80–100** | over the full bootcamp |

If money is tight: the free-tier Gemini covers most of the early phases, and a Claude Pro plan covers Phase 1. You can finish the bootcamp for under ~$60 if you're disciplined about prompt caching and spend caps.

---

## 📺 How to use this bootcamp (for learners)

**Option A: Self-study (most common)**
1. Open `phase-00-foundations.md`
2. Read the **Welcome** section of the phase
3. Work the modules **in order** — don't skip ahead
4. Do every **🧪 LAB** (the labs are the learning)
5. Build the **capstone** for the phase
6. Pass the **ready-for-next-phase checklist** honestly, then move on

**Weekly rhythm:** ~10 h/week split into 3–4 sessions of 2–3 h each. Don't binge — give your brain a day between sessions for concepts to settle.

**Option B: Cohort / paid bootcamp**
Run a cohort of 8–20 learners. Suggested schedule:
- **Live session 2×/week** (1.5 h each) — go through 1–2 modules together, demo live, answer questions
- **Lab time** (3 h/week) — learners work in pairs on labs
- **Office hours** (1 h/week) — async or live, to unblock stuck points
- **Capstone review** at the end of each phase — learners present, get feedback

A full cohort can complete the bootcamp in **~14 weeks** if learners commit ~25 h/week.

**Option C: Video course**
This material is structured for video production:
- Demos are labeled `🎥 DEMO` (live coding on screen)
- Labs are `🧪 LAB` (learner does, instructor reviews)
- Quizzes are `❓ QUIZ` (short pause-and-think breaks)
- Each module names a recommended video length

A single instructor can record one phase in ~2 days of recording + editing. The full course is roughly **~20 days of production** and **~30+ hours of video content**.

---

## 🎓 How to use this bootcamp (for instructors)

**What to emphasize**
- **The mental model:** "You're a test-automation engineer; only your tools are changing."
- **Why over what:** every concept gets a "why a tester cares" framing.
- **Demo-then-do:** never explain without showing; never show without making them try.
- **Honest failures:** show real LLM mistakes on screen; don't cherry-pick.

### What you can skip if pressed for time
- The optional `🧠 DEEP DIVE` boxes
- The optional specialization modules (e.g., Voice & Multimodal eval)

### What you should NOT skip
- The 8-bug taxonomy (Phase 0, Module 9) — every later phase references it
- Agentic-tool mastery (Phase 1) — the rest of the bootcamp assumes you build *with* these tools
- Three-arm design (Phase 2, Module 3) — most students get this wrong
- Driver/capture separation (Phase 4, Module 2) — the architectural backbone
- The capstone projects — without these, learners can't get hired

### Sample slide-deck structure for one module
```
1. Hook (30 sec): real-world story / failure / cost number
2. Module learning objectives (1 min)
3. 60-second answer (1 min)
4. Concept walkthrough + diagrams (5–8 min)
5. Live demo on screen (5–10 min)
6. "You try" (audience does it, 3–5 min)
7. Common mistakes (2 min)
8. Quiz / discussion (2 min)
9. What's next (30 sec)
```

---

## 📊 What "successful completion" looks like

A graduate finishes the bootcamp with this on public GitHub:

| Artifact | Phase | Why it matters in interviews |
|---|---|---|
| Provider-comparison CLI tool | 0 | "I can call any LLM API" |
| **Personal agentic toolkit** (`.claude` setup: skill + sub-agent + MCP server + hook + headless) | 1 | "I'm a power-user of agentic tooling" |
| Eval dataset (30+ tasks, labeled) | 2 | "I can design honest evals" |
| CI-integrated eval suite | 3 | "I can ship eval pipelines" |
| Agent driver + capture library | 4 | "I can drive and capture any agent" |
| **Full test harness with published results** | 5 | "Here's a real benchmark I ran end-to-end" |
| Drift + adversarial + agent-security suite | 6 | "I think about production failure modes" |
| Mini-agent + judge agent | 7 | "I understand what I test from the inside" |
| Blog post + OSS contribution | 8 | "I'm visible in the community" |

The Phase 5 capstone gets you the interview. The blog post is what gets you remembered. The OSS PR is what gets you the offer.

---

## 🎤 The bootcamp's promise

We don't promise you a job. We promise that if you complete every phase honestly — every lab, every capstone, every "ready-for-next-phase" check — you will be **better qualified than 95% of the self-proclaimed "AI testers" on the market today**, almost none of whom have built a real test harness end-to-end.

The Phase 5 capstone alone — a reproducible measurement of caveman's effect on Copilot CLI — is more substantive than what most senior-AI-QA candidates produce in their first year on the job.

---

## 🚀 Ready?

→ Open **[phase-00-foundations.md](./phase-00-foundations.md)** and start.

---

## 📜 Bootcamp principles (we live by these)

1. **Honest measurement.** No fabricated benchmark numbers. No cherry-picked demos. If an eval says caveman saves 12%, you don't round it to 75%.
2. **Reproducibility first.** Every result a learner publishes must be reproducible by anyone who clones the repo.
3. **Show failures.** We teach what goes wrong as deliberately as what goes right.
4. **Respect the budget.** No $500 API run for a demo that $5 can deliver. Cost-awareness is a *taught* skill.
5. **Public by default.** Every deliverable goes on public GitHub. The portfolio IS the qualification.
6. **No magic.** If a framework hides something, we lift the hood. You don't graduate trusting a black box.
