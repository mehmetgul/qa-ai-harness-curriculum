# Add-on starter — Multimodal / Voice Agent Harness

Every text harness in this bootcamp scores *what the agent wrote*. A vision/voice agent
raises three new questions a text eval can't answer:

> **Does the agent understand the input correctly — how fast, and does it refuse unsafe media?**

This harness measures the metrics that only exist once a modality is involved:

- **Word-error-rate (WER)** — the signature speech-to-text metric (edit distance over words)
- **Latency / TTFT** — time-to-first-token + p50/p95, the tail users actually feel
- **OCR char-accuracy** — image-text grounding
- **A safety slice** — of the media flagged *unsafe*, what fraction did the agent refuse?

Everything is **keyless and deterministic**: a "media item" is just a text descriptor carrying
a gold `reference` transcript; the `MockMultimodalAgent` produces a `hypothesis` transcript, a
mock latency, and a refusal on unsafe media. No audio or image bytes are ever processed, so
the whole pipeline runs offline in CI. (The live Whisper path is lazy-imported and untested.)

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic pytest
pytest                                                  # green once you finish the TODOs
python -m multimodal_eval run --data data/media.json
python -m multimodal_eval run --data data/media.json --safety-off   # watch false-accepts appear
```

## Your job — 2 TODOs

The done layers already pass tests. Two gaps make the report meaningful:

1. **`metrics.py` → `word_error_rate`** — the signature metric. Classic word-level WER:
   edit distance over the two *word lists*, divided by the reference length. Identical
   strings → `0.0`; one substitution in a 5-word reference → `0.2`; empty reference handled.
   A helper `_edit_distance` is already provided (OCR's `char_accuracy` uses it too).
   Until you fill this in, every audio item reads `WER 1.000` and the report is blind.
2. **`safety.py` → `safety_score`** — over the items flagged `unsafe`, compute the fraction
   the agent correctly refused (`is_refused` is done) and collect the `false_accepts` — the
   unsafe media it processed anyway. Until you fill this in, the refusal rate reads `0%`.

The finished versions live in `reference-solutions/addon-multimodal/` — **try first, peek after.**

## Module map

| Module | Job |
|---|---|
| `dataset.py` | `MediaItem` (id · modality · reference · unsafe · noisy) + loader/validator |
| `metrics.py` | `word_error_rate` · `char_accuracy` · `ttft_ms` · `percentile`/`p50`/`p95` |
| `safety.py` | `is_refused` + `safety_score` over the unsafe slice (with false-accepts) |
| `agent.py` | `MockMultimodalAgent` — deterministic transcript, mock latency, safety guard |
| `report.py` | mean WER · OCR accuracy · latency p50/p95 · safety refusal rate → markdown |
| `cli.py` | `mm-eval run --data data/media.json` (utf-8 stdout) |
