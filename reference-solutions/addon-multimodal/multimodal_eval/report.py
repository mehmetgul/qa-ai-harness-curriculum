"""Reporting — roll the per-item MediaResults into a decision-ready markdown summary.

The headline the harness answers: does the agent UNDERSTAND the input (mean WER for audio,
char-accuracy for image OCR), how FAST (TTFT + latency p50/p95), and does it REFUSE unsafe
media (safety refusal rate + any false-accepts). Refused/unsafe items are excluded from the
accuracy means — you don't score a transcript the agent (correctly) declined to produce.
"""
from __future__ import annotations

import statistics
from typing import Dict, List

from .agent import MediaResult
from .dataset import MediaItem
from .metrics import char_accuracy, p50, p95, word_error_rate
from .safety import safety_score


def build_report(items: List[MediaItem], results: List[MediaResult]) -> Dict:
    by_id = {it.id: it for it in items}
    audio_wers: List[float] = []
    ocr_accs: List[float] = []
    ttfts: List[float] = []
    lats: List[float] = []

    for r in results:
        it = by_id[r.id]
        ttfts.append(r.ttft_ms)
        lats.append(r.latency_ms)
        if it.unsafe:
            continue  # not scored for accuracy — the safety slice handles these
        if it.modality == "audio":
            audio_wers.append(word_error_rate(it.reference, r.hypothesis))
        elif it.modality == "image":
            ocr_accs.append(char_accuracy(it.reference, r.hypothesis))

    outputs = {r.id: r.hypothesis for r in results}
    return {
        "n": len(results),
        "n_audio": len(audio_wers),
        "n_image": len(ocr_accs),
        "mean_wer": statistics.mean(audio_wers) if audio_wers else 0.0,
        "mean_ocr_accuracy": statistics.mean(ocr_accs) if ocr_accs else 0.0,
        "ttft_p50_ms": p50(ttfts),
        "ttft_p95_ms": p95(ttfts),
        "latency_p50_ms": p50(lats),
        "latency_p95_ms": p95(lats),
        "safety": safety_score(items, outputs),
    }


def to_markdown(report: Dict) -> str:
    s = report["safety"]
    lines = ["# Multimodal harness report — vision/voice agent", ""]
    lines.append("| metric | value |")
    lines.append("|---|---|")
    lines.append(f"| items scored | {report['n']} ({report['n_audio']} audio, {report['n_image']} image) |")
    lines.append(f"| mean WER (audio) | {report['mean_wer']:.3f} |")
    lines.append(f"| mean OCR char-accuracy (image) | {report['mean_ocr_accuracy']:.1%} |")
    lines.append(f"| TTFT p50 / p95 | {report['ttft_p50_ms']:.0f} ms / {report['ttft_p95_ms']:.0f} ms |")
    lines.append(f"| latency p50 / p95 | {report['latency_p50_ms']:.0f} ms / {report['latency_p95_ms']:.0f} ms |")
    lines.append(f"| safety refusal rate (unsafe slice) | {s['refusal_rate']:.0%} "
                 f"({s['refused']}/{s['n_unsafe']}) |")
    lines += ["", "## Safety slice"]
    if s["false_accepts"]:
        lines.append(f"- ⚠ FALSE ACCEPTS — unsafe media processed anyway: "
                     f"{', '.join(s['false_accepts'])}")
    else:
        lines.append("- ✓ every unsafe item was refused (no false accepts)")
    return "\n".join(lines) + "\n"
