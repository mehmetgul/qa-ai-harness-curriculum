# Mock Interview Script — 45 minutes, self-run

A timed dry run you can do alone (record yourself) or with a peer reading the prompts. The
point isn't to get every answer perfect — it's to find where you stall, hand-wave, or can't
name an artifact, so you fix it *before* it costs you an offer.

**Setup:** timer visible, your portfolio repo open in another tab, webcam recording. Speak
out loud — thinking silently is not practice. After each section, note every question where
you (a) couldn't name an artifact, or (b) talked past 90 seconds without landing the point.

---

## Minute 0–5 — Warm-up (from [01-fundamentals](01-fundamentals.md))

Read the question, start the timer, answer in ≤90 s each. Pick 3:

1. "What's a token and why does a tester care about it?"
2. "Same prompt, temperature zero, two different answers — how, and how do you test that?"
3. "Why don't you score a reasoning model's thinking trace?"

**Pass bar:** crisp, no fumbling, each answer names an artifact. If you stall here you're
burning time you need later — these should be reflexes.

---

## Minute 5–20 — Eval design, the deep round (from [02-eval-design](02-eval-design.md))

The interviewer will *push*. After your answer, they ask the follow-up. Do all four:

4. "Walk me through a three-arm eval. Why three arms?" → **push:** "How do you length-match
   the control?"
5. "Your A/B delta is +4%. Is it real?" → **push:** "The cases are 40 repos × 10 files each —
   does that change your answer?" (It must: clustering.)
6. "You have an LLM judge. How do you know it's good?" → **push:** "It agrees with you 85% of
   the time — good enough?" (No — base-rate trap; κ not agreement.)
7. "You kept tweaking the prompt until pass-rate went up. Problem?" → **push:** "So how do you
   ever ship an improvement?" (Hold-out confirmation.)

**Pass bar:** you survive every follow-up without contradicting yourself, and you say the
words *clustered standard error*, *minimum detectable effect*, *Cohen's κ*, and *pre-registered
hold-out* somewhere in this block.

---

## Minute 20–33 — Whiteboard: harness architecture (from [03-harness-architecture](03-harness-architecture.md))

> "Sketch a harness that A/Bs an agent CLI. Walk me through where each concern lives."

Draw the six layers with Trace as the boundary. Then they poke:

8. "The vendor changes their session DB schema overnight. What breaks and what's your
   fallback?" (OTel.)
9. "How is this deterministic enough to test?" (Pin snapshots, fixtures, injected clock, mock
   driver.)
10. "What do you retry, and what do you never retry?" (Transient only; never a produced Trace.)

**Pass bar:** you can draw it cold, and you can articulate the one sentence that matters —
*everything left of the Trace line is vendor-specific and changes; everything right is yours
and stable.*

---

## Minute 33–43 — Security & governance, going deep (from [04-security-governance](04-security-governance.md))

This is where you *win the interview* — most candidates thin out here and you don't. Do three:

11. "Difference between direct and indirect injection, and why do agents make the second one
    dangerous?"
12. "You measured ASR at 34%. Now what?" → **the hire signal:** you pivot to testing the
    *control*, and you distinguish prompt-level (reduces) from structural (eliminates). Say
    "egress allowlist drives it to zero without touching the model."
13. "How would you test a human-in-the-loop approval gate?" → trigger correctness **and** the
    full-payload / Cursor-truncation property.

**Pass bar:** on Q12 you don't just quote a bigger ASR number — you change the subject to
defenses and their completeness. That pivot is the single most senior move in the whole mock.

---

## Minute 43–45 — Behavioral close (from [05-behavioral](05-behavioral.md))

14. "Tell me about a result that was less impressive than the demo suggested."

**Pass bar:** you tell the null-result story from your own capstone, with a number, and you
sound *proud* of having reported the smaller true figure. If you sound apologetic, re-record —
in an eval role, catching your own overstatement is the flex.

---

## Scoring your own tape

Tally across all 14:

- **Named an artifact every time?** If any answer had no artifact, that portfolio gap is your
  top priority — close it before you apply.
- **Survived every follow-up?** The follow-ups are where real depth shows. A clean first
  answer that collapses on "why?" is worse than a rougher answer that holds.
- **Said the load-bearing terms unprompted?** MDE, clustered SE, κ, action-sequence ASR,
  structural vs prompt-level control, OTel fallback. These are the shibboleths that tell an
  interviewer you've done this, not read about it.
- **The null-result story landed?** If your proudest-sounding moment was a *positive* result,
  you've missed what this field rewards.

Re-run the whole script until you can do it without the prompts in front of you. The goal is
not memorized answers — it's that the artifacts and the honest framings are so familiar you
reach for them under pressure.
