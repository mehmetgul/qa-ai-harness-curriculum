"""Reference-solution tests — green with no API keys (judge is injected as a fake)."""
from pathlib import Path

import pytest

from eval_craft.dataset import load_tasks, save_tasks, validate_unique_ids
from eval_craft.schema import EvalTask, Grade
from eval_craft.scorers import exact_match, keyword_match, llm_judge, pairwise_judge
from eval_craft.stats import discordant_pairs, mcnemar_exact, pass_rate, wilson_ci
from eval_craft.compare import score_arm, summary

DATA = Path(__file__).resolve().parent.parent / "data" / "tasks.jsonl"


def test_load_and_roundtrip(tmp_path):
    tasks = load_tasks(DATA)
    assert len(tasks) >= 6
    p = tmp_path / "o.jsonl"
    save_tasks(tasks, p)
    assert load_tasks(p) == tasks


def test_duplicate_ids_rejected():
    with pytest.raises(ValueError):
        validate_unique_ids([EvalTask(id="x", prompt="a"), EvalTask(id="x", prompt="b")])


def test_scorers():
    t = EvalTask(id="a", prompt="q", reference="Paris", keywords=["Paris"])
    assert exact_match(t, "paris").passed
    assert keyword_match(t, "It is Paris").passed


def test_llm_judge_with_fake():
    t = EvalTask(id="a", prompt="q", reference="Paris")
    g = llm_judge(t, "Paris", judge_fn=lambda task, ans: (True, "correct"))
    assert g.passed and g.rationale == "correct"


def test_pairwise_position_swap_control():
    # A judge that always says the FIRST candidate wins -> pure position bias -> tie (None).
    biased = lambda task, ans: (True, "first looks better")
    assert pairwise_judge(EvalTask(id="a", prompt="q"), "x", "y", biased) is None
    # A judge that genuinely prefers the answer containing 'good' -> stable winner.
    real = lambda task, ans: ("good" in ans.split("[B]")[0], "A has 'good'")
    assert pairwise_judge(EvalTask(id="a", prompt="q"), "good", "bad", real) == "A"


def test_mcnemar_exact():
    assert mcnemar_exact(0, 0) == 1.0
    assert mcnemar_exact(5, 5) == 1.0            # perfectly balanced -> not significant
    assert mcnemar_exact(10, 0) < 0.01           # all discordance one way -> significant
    assert 0.0 <= mcnemar_exact(8, 2) <= 1.0


def test_wilson_bounds():
    lo, hi = wilson_ci(8, 10)
    assert 0.0 <= lo <= 0.8 <= hi <= 1.0


def test_end_to_end_summary():
    tasks = load_tasks(DATA)
    answers = {t.id: " ".join(t.keywords) for t in tasks}
    grades = score_arm(tasks, answers, keyword_match, "mock")
    assert summary(grades)["n"] == len(tasks)
    assert 0.0 <= pass_rate(grades) <= 1.0
    assert discordant_pairs(grades, grades) == (0, 0)
