"""Green on a clean clone (needs only pydantic + pytest). Tests the provided plumbing;
your lab is to implement llm_judge + mcnemar_exact and add tests for them.
"""
from pathlib import Path

import pytest

from eval_craft.dataset import load_tasks, save_tasks, validate_unique_ids
from eval_craft.schema import EvalTask
from eval_craft.scorers import exact_match, keyword_match
from eval_craft.stats import discordant_pairs, pass_rate, wilson_ci
from eval_craft.compare import score_arm, summary
from eval_craft.scorers import keyword_match as kw

DATA = Path(__file__).resolve().parent.parent / "data" / "tasks.jsonl"


def test_load_sample_dataset():
    tasks = load_tasks(DATA)
    assert len(tasks) >= 6
    assert all(isinstance(t, EvalTask) for t in tasks)


def test_duplicate_ids_rejected():
    with pytest.raises(ValueError):
        validate_unique_ids([EvalTask(id="x", prompt="a"), EvalTask(id="x", prompt="b")])


def test_roundtrip(tmp_path):
    tasks = [EvalTask(id="t1", prompt="hi", keywords=["hi"])]
    p = tmp_path / "out.jsonl"
    save_tasks(tasks, p)
    assert load_tasks(p) == tasks


def test_exact_match():
    t = EvalTask(id="a", prompt="cap of France", reference="Paris")
    assert exact_match(t, "paris").passed
    assert not exact_match(t, "London").passed


def test_keyword_match_fraction():
    t = EvalTask(id="b", prompt="q", keywords=["alpha", "beta"])
    assert keyword_match(t, "alpha and beta").passed
    assert not keyword_match(t, "gamma only").passed


def test_wilson_and_pass_rate():
    tasks = load_tasks(DATA)
    answers = {t.id: " ".join(t.keywords) for t in tasks}
    grades = score_arm(tasks, answers, kw, "mock")
    assert 0.0 <= pass_rate(grades) <= 1.0
    lo, hi = wilson_ci(sum(g.passed for g in grades), len(grades))
    assert 0.0 <= lo <= hi <= 1.0
    assert summary(grades)["n"] == len(tasks)


def test_discordant_pairs():
    from eval_craft.schema import Grade
    ctrl = [Grade(task_id="1", passed=True), Grade(task_id="2", passed=False)]
    trt = [Grade(task_id="1", passed=False), Grade(task_id="2", passed=True)]
    b, c = discordant_pairs(ctrl, trt)
    assert (b, c) == (1, 1)
