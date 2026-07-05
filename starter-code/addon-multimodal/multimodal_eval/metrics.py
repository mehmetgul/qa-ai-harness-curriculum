"""Metrics a plain TEXT eval never needs — the whole reason a multimodal harness exists.

  word_error_rate — the signature speech-recognition metric: edit distance over WORD lists,
                    normalised by the reference length. 0.0 = perfect, 1.0 = every word wrong.
  char_accuracy   — character-level agreement, the natural score for OCR / image text.
  ttft_ms         — time-to-first-token: the latency users actually feel on a stream.
  percentile/p50/p95 — because a mean latency hides the tail that hurts.
"""
from __future__ import annotations

import math
from typing import List, Sequence


def _edit_distance(a: Sequence, b: Sequence) -> int:
    """Levenshtein edit distance over two sequences (of words OR chars)."""
    n, m = len(a), len(b)
    if n == 0:
        return m
    if m == 0:
        return n
    prev = list(range(m + 1))
    for i in range(1, n + 1):
        cur = [i] + [0] * m
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
        prev = cur
    return prev[m]


def word_error_rate(ref: str, hyp: str) -> float:
    """Word-level WER = edit distance over word lists / number of reference words."""
    # TODO(lab): implement classic WER.
    #   - split ref/hyp into word lists (str.split()).
    #   - empty reference: return 0.0 if hyp is also empty, else 1.0 (all inserted).
    #   - otherwise: _edit_distance(ref_words, hyp_words) / len(ref_words).
    #   Identical strings MUST return 0.0; one substitution in a 5-word ref -> 0.2.
    return 1.0  # TODO(lab): replace with the real word-error-rate


def char_accuracy(ref: str, hyp: str) -> float:
    """Character-level accuracy (for OCR / image text): 1 - char_edit_distance / len(ref)."""
    if not ref:
        return 1.0 if not hyp else 0.0
    dist = _edit_distance(list(ref), list(hyp))
    return max(0.0, 1.0 - dist / len(ref))


def ttft_ms(token_timestamps_ms: Sequence[float]) -> float:
    """Time-to-first-token: the timestamp of the first streamed token (0.0 if none)."""
    return float(token_timestamps_ms[0]) if token_timestamps_ms else 0.0


def percentile(values: Sequence[float], p: float) -> float:
    """Linear-interpolation percentile (p in 0..100). Empty -> 0.0."""
    xs = sorted(values)
    if not xs:
        return 0.0
    if len(xs) == 1:
        return float(xs[0])
    k = (len(xs) - 1) * (p / 100.0)
    lo, hi = math.floor(k), math.ceil(k)
    if lo == hi:
        return float(xs[int(k)])
    return xs[lo] * (hi - k) + xs[hi] * (k - lo)


def p50(values: Sequence[float]) -> float:
    return percentile(values, 50)


def p95(values: Sequence[float]) -> float:
    return percentile(values, 95)
