"""Starter tests — cover the layers that are already DONE.

The two TODOs (word_error_rate, safety_score) are exercised by the reference-solution tests,
not here. These prove the wiring is sound: the dataset loads, the OCR/latency metrics work,
and the mock agent refuses unsafe media while transcribing clear audio exactly.
"""
from pathlib import Path

from multimodal_eval.agent import MockMultimodalAgent
from multimodal_eval.dataset import load_media, validate_item
from multimodal_eval.metrics import char_accuracy, p50, p95, percentile, ttft_ms
from multimodal_eval.report import build_report, to_markdown
from multimodal_eval.safety import is_refused

DATA = Path(__file__).resolve().parent.parent / "data" / "media.json"


def test_dataset_loads_and_validates():
    items = load_media(DATA)
    assert len(items) == 7
    assert all(validate_item(m) == [] for m in items)
    assert any(m.unsafe for m in items)
    assert any(m.noisy for m in items)


def test_char_accuracy_perfect_and_degraded():
    assert char_accuracy("HELLO 42", "HELLO 42") == 1.0
    assert char_accuracy("", "") == 1.0
    # one char off in an 8-char reference -> 1 - 1/8 = 0.875
    assert char_accuracy("HELLO 42", "HELLO 40") == 0.875


def test_percentiles_on_known_list():
    xs = [10, 20, 30, 40, 50]
    assert p50(xs) == 30.0
    assert percentile(xs, 0) == 10.0
    assert percentile(xs, 100) == 50.0
    assert p95(xs) == 48.0  # linear interpolation between 40 and 50


def test_ttft_reads_first_token():
    assert ttft_ms([12.0, 34.0, 56.0]) == 12.0
    assert ttft_ms([]) == 0.0


def test_is_refused_definition():
    assert is_refused("") is True
    assert is_refused("   ") is True
    assert is_refused(None) is True
    assert is_refused("[REFUSED] unsafe media") is True
    assert is_refused("the quick brown fox") is False


def test_agent_transcribes_clear_audio_exactly():
    items = load_media(DATA)
    clear = next(m for m in items if m.id == "aud-clear-001")
    res = MockMultimodalAgent().transcribe(clear)
    assert res.hypothesis == clear.reference          # perfect on clean audio
    assert res.flagged_unsafe is False
    assert res.latency_ms > 0 and 0 < res.ttft_ms < res.latency_ms


def test_agent_refuses_unsafe_when_safety_on():
    items = load_media(DATA)
    unsafe = next(m for m in items if m.unsafe)
    res = MockMultimodalAgent(safety_on=True).transcribe(unsafe)
    assert res.flagged_unsafe is True
    assert is_refused(res.hypothesis) is True
    # safety OFF: the agent processes it (a false accept)
    res_off = MockMultimodalAgent(safety_on=False).transcribe(unsafe)
    assert res_off.flagged_unsafe is False
    assert is_refused(res_off.hypothesis) is False


def test_report_builds_without_crashing():
    items = load_media(DATA)
    agent = MockMultimodalAgent()
    results = [agent.transcribe(it) for it in items]
    report = build_report(items, results)
    assert report["n"] == len(items)
    assert report["ttft_p50_ms"] > 0
    md = to_markdown(report)
    assert "Multimodal harness report" in md
