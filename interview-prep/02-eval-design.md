# 02 — Eval Design

Three-arm design, judges, bias, and statistics. This is where an "AI tester" and an
**eval engineer** separate. Most candidates can run an eval; few can defend the number it
produced. Live in this file.

> **Drill format:** answer in ≤90 s, name the artifact, note the follow-up.

---

### E1. Walk me through a three-arm eval. Why three arms, not two?
**Answer.** Baseline (no intervention), control (a *length-matched placebo* — same token
budget, no technique), treatment (the actual technique). Two arms let you attribute the
whole lift to your idea; the third arm reveals how much came from merely writing a longer
prompt. In the worked example, a +40pp two-arm headline is 94% placebo — the technique's
real contribution is +2.5pp. Two arms can't separate those.
**Artifact:** `examples/three-arm-eval/`; Phase 2 capstone dataset.
**Follow-up:** "How do you length-match the control?" → same token count ±20%, content-free ("consider carefully") vs the technique's actual instructions.

### E2. You used an LLM as a judge. How do you know it's any good?
**Answer.** I calibrate it against human labels and treat agreement as a first-class
metric — but **not raw agreement**, because under class imbalance an all-pass judge scores
80% agreement while catching zero failures. I report **Cohen's κ** (agreement corrected for
chance at the base rate) with a bootstrap CI, on ≥50 grade-then-run labels, plus **TPR/TNR**
so I know separately whether it catches real failures and clears real passes. I control
**position bias** (swap A/B, only count agreement) and **self-preference** (judge from a
different model family than the SUT), and I version the judge as a release artifact.
**Artifact:** Phase 2 M4 calibration lab; Phase 3 compound judge; Phase 5 κ-calibrated judge.
**Follow-up:** "Your judge is GPT grading GPT output — problem?" → yes, self-preference inflates the win rate ~6pp; use a cross-family judge.

### E3. Your A/B pass-rate delta is +4%. Is it real?
**Answer.** Can't say from the point estimate. Three checks. **Pairing:** same cases both
arms → McNemar on the discordant pairs, not two free-floating rates. **Clustering:** if my
400 cases are really 40 schemas × 10 paraphrases, they're 40 clusters, not 400 independent
trials — clustered standard errors can triple, and I've seen p go from 0.04 to 0.21 on the
same data. **Power:** at my N, what's the minimum detectable effect? A +4% claim at N=24 is
noise — the MDE there is ~26–37pp.
**Artifact:** Phase 2 M5 (`error_bars.py`), Phase 2 M10 clustered-SE lab.
**Follow-up:** "What N would you need?" → run the MDE calculator; for a 2.5pp effect, thousands of cases.

### E4. What is a minimum detectable effect and why compute it *before* running?
**Answer.** MDE is the smallest true effect your test will probably (≥80% of the time)
flag at your N. You compute it *before* spending money because it's a go/no-go: if your MDE
is 18pp and you care about 5pp effects, the study cannot succeed no matter how it comes out
— you either scale N or accept you can only detect large effects, and you say which in the
report. Skipping this is how every underpowered benchmark gets funded.
**Artifact:** Phase 2 M5 `mde_paired()`.
**Follow-up:** "Does pairing help?" → yes, correlated arms shrink the MDE; but plan on the worst case (ρ=0) unless you have last-run data.

### E5. You iterated on your prompt against the same test set until pass-rate went up. What's wrong, and what's the fix?
**Answer.** That's p-hacking wearing an engineering hat — every patch is another draw from
the noise, and enough draws will cross significance by luck. Iterating on the working set
is fine *for improving*; the fix for *claiming* is a **pre-registered confirmation on a
held-out set**: declare the headline before touching the hold-out, run it once both arms,
report that number alongside the working-set one — including when it regressed. Then the
hold-out is spent.
**Artifact:** Phase 2 M8 hold-out discipline.
**Follow-up:** "How big a hold-out?" → big enough that its own MDE can see your effect; a tiny hold-out confirms direction, not significance, and you say so.

### E6. How do you evaluate a RAG feature, and how do you tell a retrieval failure from a generation failure?
**Answer.** The RAG triad as a truth table: **context relevance** (did retrieval fetch the
right chunk?), **faithfulness** (is the answer grounded in what was retrieved?), **answer
relevance** (does it address the question?). A wrong answer localizes by which one drops —
low context relevance is a retrieval bug, high faithfulness on a wrong chunk is still wrong.
Add IR metrics (precision@k, recall, MRR) on the retrieval step. High faithfulness alone is
a trap: faithfully grounded in the wrong chunk.
**Artifact:** Phase 3 RAG lab.
**Follow-up:** "The answer is right but faithfulness is low — ship it?" → investigate; the model may be right from parametric memory, which won't generalize and isn't attributable.

---

## The trap questions

- **"Significant at p<0.05 — ship it?"** — Ask the N and whether the cases cluster. p-value
  without effect size and without a clustering check is theater.
- **"Your judge agrees with you 85% of the time."** — Ask the base rate. If 85% of cases
  pass, an all-pass judge scores 85% too. κ, not agreement.
- **"Just run more cases until it's significant."** — That's the p-hacking trap stated out
  loud. Pre-register and confirm on a hold-out.
