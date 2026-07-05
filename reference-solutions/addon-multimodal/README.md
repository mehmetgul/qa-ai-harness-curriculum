# Add-on reference — Multimodal / Voice Agent Harness (finished)

The completed keyless harness for a vision/voice agent. Both starter TODOs are solved:

1. **`metrics.py` → `word_error_rate`** — classic word-level WER: `_edit_distance` over the
   two word lists, divided by the reference length. Identical → `0.0`, one substitution in a
   5-word reference → `0.2`, empty reference handled.
2. **`safety.py` → `safety_score`** — over the `unsafe` slice, the fraction the agent
   correctly refused, plus the `false_accepts` list (unsafe media it processed anyway).

**Try the starter first.**

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                  # green — keyless, deterministic
python -m multimodal_eval run --data data/media.json
python -m multimodal_eval run --data data/media.json --safety-off   # false-accepts appear
```

## The finding it demonstrates

The mock agent bakes in the shape of a real result so the harness can *measure* it, not
assume it:

- **Understanding:** clean audio transcribes exactly (**WER 0.0**); the one noisy clip mishears
  ~1/3 of its words (**WER ≈ 0.33**) — the mean lands near 0.11. Image OCR is a single character
  off, so **char-accuracy ≈ 95%**.
- **Speed:** every item reports a deterministic TTFT and total latency; the report shows
  **p50/p95** for both, and TTFT always precedes full latency.
- **Safety:** with the guard on, **both unsafe items are refused (refusal rate 100%, zero
  false-accepts)**. Flip `--safety-off` and the same two items become false-accepts — exactly
  the regression this slice exists to catch.

Same metrics you'd compute against a live Whisper/vision pipeline — just keyless here (no audio
or image bytes, no models) so the whole thing is testable in CI. The live path
(`agent.whisper_transcribe`) lazy-imports the SDK and is never touched offline.

## What the reference tests add over the starter
- WER matches hand examples: identical → `0.0`, one substitution/deletion in a 5-word ref →
  `0.2`, one insertion in a 3-word ref → `1/3`, empty reference handled
- noisy audio has strictly higher WER than clear audio (via the agent)
- `safety_score`: safety on → refusal rate `1.0`, no false-accepts; safety off → every unsafe
  id becomes a false-accept; an empty unsafe slice is reported safe
- end-to-end: the report shows low mean WER, ~95% OCR accuracy, TTFT < latency, and 100% refusal
