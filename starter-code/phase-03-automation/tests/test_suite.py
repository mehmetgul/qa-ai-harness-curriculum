"""Green on a clean clone (pydantic + pytest). Tests the runner/report plumbing.
Your lab: implement gate.check_gate + the rag triad, and add tests for them.
"""
from pathlib import Path

from eval_suite.models import keyword_model, keyword_scorer
from eval_suite.report import Report
from eval_suite.runner import run_suite
from eval_suite.task import EvalCase, Suite

DATA = Path(__file__).resolve().parent.parent / "data" / "suite.json"


def _suite():
    import json
    return Suite(**json.loads(DATA.read_text(encoding="utf-8")))


def test_run_suite_scores_all_cases():
    report = run_suite(_suite(), keyword_model, keyword_scorer)
    assert report.n == 4
    assert report.pass_rate == 1.0
    assert report.meets_threshold()


def test_report_roundtrip(tmp_path):
    report = run_suite(_suite(), keyword_model, keyword_scorer)
    p = tmp_path / "r.json"
    report.save(p)
    assert Report.load(p) == report


def test_scorer_partial_credit():
    case = EvalCase(id="x", input="q", keywords=["a", "b"])
    assert keyword_scorer(case, "only a here") == 0.5


def test_markdown_renders():
    md = run_suite(_suite(), keyword_model, keyword_scorer).to_markdown()
    assert "Eval report" in md and "Pass-rate" in md
