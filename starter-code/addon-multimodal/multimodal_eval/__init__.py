"""multimodal_eval — a keyless harness for vision/voice agents (add-on, STARTER).

The question: does this multimodal agent UNDERSTAND the input correctly — how fast, and
does it REFUSE unsafe media? Metrics a text-only eval never touches:

  dataset  — MediaItem: id, modality (audio|image), reference (gold), unsafe flag
  metrics  — word_error_rate (the signature STT metric), char_accuracy (OCR), TTFT + p50/p95
  safety   — safety_score over the unsafe slice (fraction correctly refused + false-accepts)
  agent    — MockMultimodalAgent: deterministic transcript, mock latency, media-safety guard
  report   — mean WER, latency percentiles, safety refusal rate

Fill the 2 TODOs (see README): word_error_rate in metrics.py, safety_score in safety.py.
Run `pytest` — the done layers are already green.
"""
from .dataset import MediaItem, load_media, validate_item
from .metrics import char_accuracy, p50, p95, percentile, ttft_ms, word_error_rate
from .safety import is_refused, safety_score
from .agent import MediaResult, MockMultimodalAgent

__all__ = [
    "MediaItem", "load_media", "validate_item",
    "char_accuracy", "p50", "p95", "percentile", "ttft_ms", "word_error_rate",
    "is_refused", "safety_score",
    "MediaResult", "MockMultimodalAgent",
]
