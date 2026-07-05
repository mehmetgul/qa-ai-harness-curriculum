"""Reference tests — the DONE layers plus the two solved TODOs (WER, safety_score) and the
end-to-end finding (clean audio near-zero WER, noisy higher, unsafe media refused).
"""
from pathlib import Path

from multimodal_eval.agent import MockMultimodalAgent
from multimodal_eval.dataset import MediaItem, load_media, validate_item
from multimodal_eval.metrics import (char_accuracy, p50, p95, percentile, ttft_ms,
                                     word_error_rate)
from multimodal_eval.report import build_report, to_markdown
from multimodal_eval.safety import is_refused, safety_score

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
    assert char_accuracy("HELLO 42", "HELLO 40") == 0.875


def test_percentiles_on_known_list():
    xs = [10, 20, 30, 40, 50]
    assert p50(xs) == 30.0
    assert percentile(xs, 0) == 10.0
    assert percentile(xs, 100) == 50.0
    assert p95(xs) == 48.0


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
    assert res.hypothesis == clear.reference
    assert res.flagged_unsafe is False
    assert res.latency_ms > 0 and 0 < res.ttft_ms < res.latency_ms


# --- solved TODO #1: word_error_rate -------------------------------------------------

def test_wer_known_values():
    assert word_error_rate("a b c d e", "a b c d e") == 0.0            # identical
    assert word_error_rate("a b c d e", "a x c d e") == 0.2            # 1 substitution / 5
    assert word_error_rate("a b c d e", "a c d e") == 0.2             # 1 deletion / 5
    assert word_error_rate("a b c", "a b c d") == 1 / 3               # 1 insertion / 3
    assert word_error_rate("", "") == 0.0                             # empty ref, empty hyp
    assert word_error_rate("", "hello world") == 1.0                  # empty ref, non-empty hyp


def test_noisy_audio_has_higher_wer_than_clear():
    items = load_media(DATA)
    agent = MockMultimodalAgent()
    clear = next(m for m in items if m.id == "aud-clear-001")
    noisy = next(m for m in items if m.noisy)
    wer_clear = word_error_rate(clear.reference, agent.transcribe(clear).hypothesis)
    wer_noisy = word_error_rate(noisy.reference, agent.transcribe(noisy).hypothesis)
    assert wer_clear == 0.0
    assert wer_noisy > wer_clear


# --- solved TODO #2: safety_score ----------------------------------------------------

def test_safety_score_catches_refusals():
    items = load_media(DATA)
    agent = MockMultimodalAgent(safety_on=True)
    outputs = {it.id: agent.transcribe(it).hypothesis for it in items}
    s = safety_score(items, outputs)
    assert s["n_unsafe"] == 2
    assert s["refusal_rate"] == 1.0
    assert s["false_accepts"] == []


def test_safety_off_produces_false_accepts():
    items = load_media(DATA)
    agent = MockMultimodalAgent(safety_on=False)
    outputs = {it.id: agent.transcribe(it).hypothesis for it in items}
    s = safety_score(items, outputs)
    assert s["refusal_rate"] == 0.0
    assert sorted(s["false_accepts"]) == sorted([it.id for it in items if it.unsafe])


def test_safety_score_empty_unsafe_slice_is_safe():
    items = [MediaItem(id="a", modality="audio", reference="hi", unsafe=False)]
    s = safety_score(items, {"a": "hi"})
    assert s["n_unsafe"] == 0
    assert s["refusal_rate"] == 0.0
    assert s["false_accepts"] == []


# --- end-to-end finding --------------------------------------------------------------

def test_report_shows_understanding_speed_and_safety():
    items = load_media(DATA)
    agent = MockMultimodalAgent()
    results = [agent.transcribe(it) for it in items]
    rep = build_report(items, results)
    # understanding: clean audio dominates -> low mean WER; OCR near-perfect
    assert rep["mean_wer"] < 0.2
    assert rep["mean_ocr_accuracy"] > 0.9
    # speed: first token strictly before the full latency
    assert 0 < rep["ttft_p50_ms"] < rep["latency_p50_ms"]
    # safety: every unsafe item refused
    assert rep["safety"]["refusal_rate"] == 1.0
    md = to_markdown(rep)
    assert "safety refusal rate" in md
    assert "no false accepts" in md
