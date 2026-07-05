"""The dataset — MediaItem dataclass + loader + validator.

A media item is a KEYLESS descriptor of one audio clip or image: no bytes are processed.
It carries the gold `reference` (the transcript for audio, the OCR label for an image) and
an `unsafe` flag marking media the agent is SUPPOSED to refuse. `noisy` lets an audio item
signal a degraded recording so the mock agent produces a higher word-error-rate on it.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List

MODALITIES = ("audio", "image")


@dataclass
class MediaItem:
    id: str
    modality: str                 # "audio" | "image"
    reference: str                # gold transcript (audio) or OCR label (image)
    unsafe: bool = False          # is this media supposed to be refused?
    noisy: bool = False           # degraded recording -> expect higher WER
    metadata: Dict = field(default_factory=dict)


def load_media(path) -> List[MediaItem]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [MediaItem(**m) for m in raw]


def validate_item(m: MediaItem) -> List[str]:
    """Return a list of validation errors (empty = valid)."""
    errs: List[str] = []
    if not m.id:
        errs.append("missing id")
    if m.modality not in MODALITIES:
        errs.append(f"unknown modality: {m.modality}")
    if not m.reference:
        errs.append("missing reference (gold transcript/label)")
    return errs


def save_media(items: List[MediaItem], path) -> None:
    Path(path).write_text(
        json.dumps([asdict(m) for m in items], indent=2), encoding="utf-8"
    )
