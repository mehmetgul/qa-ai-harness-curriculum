"""Reference-solution tests — runner, gate, and the RAG triad. No API keys needed."""
from pathlib import Path

from eval_suite.gate import check_gate
from eval_suite.models import keyword_model, keyword_scorer
from eval_suite.rag import groundedness, rag_triad
from eval_suite.report import Report
from eval_suite.runner import run_suite
from eval_suite.task import EvalCase, Suite

DATA = Path(__file__).resolve().parent.parent / "data" / "suite.json"


def _suite():
    import json
    return Suite(**json.loads(DATA.read_text(encoding="utf-8")))


def _report(pass_rate: float, threshold: float = 0.7) -> Report:
    return Report(suite="s", threshold=threshold, n=10,
                  passed=int(pass_rate * 10), pass_rate=pass_rate, results=[])


def test_run_suite():
    report = run_suite(_suite(), keyword_model, keyword_scorer)
    assert report.n == 4 and report.pass_rate == 1.0


def test_gate_passes_when_green():
    assert check_gate(_report(0.9), _report(0.9)).ok


def test_gate_fails_below_threshold():
    r = check_gate(_report(0.5, threshold=0.7))
    assert not r.ok and any("threshold" in x for x in r.reasons)


def test_gate_fails_on_regression():
    r = check_gate(_report(0.80), baseline=_report(0.90), tolerance=0.02)
    assert not r.ok and any("regression" in x for x in r.reasons)


def test_gate_allows_within_tolerance():
    assert check_gate(_report(0.89), baseline=_report(0.90), tolerance=0.02).ok


def test_rag_triad_localises_failure():
    context = "The meeting is at 3pm on Tuesday."
    faithful = rag_triad("What time is the meeting?", context, "The meeting is at 3pm.")
    assert faithful["groundedness"] == 1.0          # every content word supported
    assert 0.0 < faithful["context_relevance"] <= 1.0
    # A hallucinated fact drops groundedness below a faithful answer's.
    hallucinated = groundedness("The meeting is on Mars.", context)
    assert hallucinated < faithful["groundedness"]
    assert hallucinated < 1.0
