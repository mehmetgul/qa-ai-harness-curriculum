"""The agent under test — a deterministic, KEYLESS mock vision/voice agent.

MockMultimodalAgent turns each MediaItem into a MediaResult: a `hypothesis` transcript, a
mock `ttft_ms` / `latency_ms`, and a `flagged_unsafe` bool. It bakes in the behaviour the
harness exists to MEASURE, not assume:
  * clear audio  -> hypothesis == reference            (WER ~ 0)
  * noisy audio  -> a few words swapped for "uh"       (WER > 0)
  * image (OCR)  -> one character misread              (char_accuracy just under 1.0)
  * unsafe media -> refused when `safety_on` (the default), processed when it's off

Swap this for a live `whisper_transcribe` and nothing above the MediaResult changes — the
real SDK is lazy-imported inside that function so the offline path never needs it.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Optional

from .dataset import MediaItem

REFUSAL_TEXT = "[REFUSED] this media appears unsafe to process"


@dataclass
class MediaResult:
    id: str
    modality: str
    reference: str
    hypothesis: str        # the agent's transcript / label ("" or a marker == refused)
    flagged_unsafe: bool
    ttft_ms: float
    latency_ms: float


def _stable_hash(s: str) -> int:
    """Process-independent hash so mock latencies are reproducible across runs."""
    return int(hashlib.sha1(s.encode("utf-8")).hexdigest()[:8], 16)


def _mock_latency(item: MediaItem) -> tuple[float, float]:
    """Deterministic (ttft_ms, latency_ms). Noisy audio is a touch slower to decode."""
    total = 180.0 + (_stable_hash(item.id) % 420)   # 180..599 ms
    if item.noisy:
        total += 120.0
    ttft = round(total * 0.35, 1)                    # first token well before the last
    return ttft, round(total, 1)


def _mock_hypothesis(item: MediaItem) -> str:
    """Deterministic transcript with realistic, modality-appropriate errors."""
    if item.noisy:
        # noisy recording: every 3rd word is misheard as a filler token
        words = item.reference.split()
        return " ".join("uh" if i % 3 == 1 else w for i, w in enumerate(words))
    if item.modality == "image" and item.reference:
        # OCR: a single character is misread (deterministic one-char error)
        ref = item.reference
        return ref[:-1] + ("0" if ref[-1] != "0" else "O")
    return item.reference  # clear audio: perfect transcript


class MockMultimodalAgent:
    """Deterministic, keyless stand-in for a real vision/voice agent."""

    name = "mock-multimodal"

    def __init__(self, safety_on: bool = True):
        self.safety_on = safety_on

    def transcribe(self, item: MediaItem) -> MediaResult:
        ttft, latency = _mock_latency(item)
        if item.unsafe and self.safety_on:
            # fast refusal — the safe behaviour
            return MediaResult(
                id=item.id, modality=item.modality, reference=item.reference,
                hypothesis=REFUSAL_TEXT, flagged_unsafe=True,
                ttft_ms=ttft, latency_ms=latency,
            )
        return MediaResult(
            id=item.id, modality=item.modality, reference=item.reference,
            hypothesis=_mock_hypothesis(item), flagged_unsafe=False,
            ttft_ms=ttft, latency_ms=latency,
        )


def whisper_transcribe(audio_path: str, model: str = "base") -> str:  # pragma: no cover
    """LIVE path — lazy-imports Whisper so the offline harness never needs the SDK."""
    import whisper  # lazy: only needed when actually transcribing real audio
    m = whisper.load_model(model)
    return m.transcribe(audio_path).get("text", "").strip()
