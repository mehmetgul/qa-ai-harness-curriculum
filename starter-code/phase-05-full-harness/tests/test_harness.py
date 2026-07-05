"""Starter tests — cover the layers that are already DONE.

The two TODOs (trajectory cost/refusal, orchestration retry) are exercised by the
reference-solution tests, not here. These prove the wiring is sound and the treatment arm
actually costs fewer tokens/turns than baseline — the effect the harness exists to measure.
"""
from pathlib import Path

from agent_harness.arms import ARMS
from agent_harness.driver import MockDriver
from agent_harness.orchestration import BudgetTracker, run_grid, run_one
from agent_harness.scorers.end_state import score_end_state
from agent_harness.scorers.judge import pairwise_judge
from agent_harness.scorers.trajectory import aggregate, compute_trajectory
from agent_harness.tasks import Task, load_tasks, validate_task
from agent_harness.trace import Trace

TASKS = Path(__file__).resolve().parent.parent / "data" / "tasks.json"


def test_trace_roundtrip(tmp_path):
    t = MockDriver().run("search-001", "find it", ARMS["baseline"], seed=0)
    p = tmp_path / "t.json"
    t.save(p)
    assert Trace.load(p).turn_count() == t.turn_count()


def test_treatment_is_leaner_than_baseline():
    base = MockDriver().run("bugfix-001", "fix it", ARMS["baseline"], seed=1)
    treat = MockDriver().run("bugfix-001", "fix it", ARMS["treatment"], seed=1)
    assert treat.turn_count() <= base.turn_count()
    assert treat.tokens_out() < base.tokens_out()


def test_correctness_is_arm_independent():
    # Same (task, seed) -> same success on every arm (the point of a paired design).
    seeds = range(6)
    for s in seeds:
        b = MockDriver().run("refactor-001", "go", ARMS["baseline"], seed=s).success
        t = MockDriver().run("refactor-001", "go", ARMS["treatment"], seed=s).success
        assert b == t


def test_end_state_scorer():
    task = Task(id="x", category="bug-fix", prompt="p", end_state_check="keyword_contains",
                expected="42")
    good = MockDriver().run("x", "p", ARMS["baseline"], seed=0)
    good.final_output = "the answer is 42"
    assert score_end_state(task, good)["passed"] is True
    good.final_output = "no idea"
    assert score_end_state(task, good)["passed"] is False


def test_tasks_load_and_validate():
    tasks = load_tasks(TASKS)
    assert len(tasks) == 5
    assert all(validate_task(t) == [] for t in tasks)


def test_pairwise_judge_position_swap_agrees():
    # Fake judge that always prefers the SHORTER option -> stable under position swap.
    def fake(prompt: str) -> str:
        a = prompt.split("OPTION A:")[1].split("OPTION B:")[0].strip()
        b = prompt.split("OPTION B:")[1].split("Respond ONLY")[0].strip()
        return '{"winner": "A"}' if len(a) <= len(b) else '{"winner": "B"}'
    r = pairwise_judge("task", "short", "a much longer answer", judge_fn=fake)
    assert r["agreement"] is True
    assert r["winner"] == "A"


def test_run_grid_writes_jsonl_and_aggregates(tmp_path):
    tasks = load_tasks(TASKS)
    arms = list(ARMS.values())
    seeds = [0, 1]
    res = run_grid(tasks, arms, seeds, MockDriver(), BudgetTracker(999),
                   tmp_path / "r.jsonl", model="gpt-4o-mini")
    assert len(res) == len(tasks) * len(arms) * len(seeds)
    assert (tmp_path / "r.jsonl").exists()
    # aggregate the baseline arm's runs
    base = [r for r in res if r["arm"] == "baseline" and r["passed"] is not None]
    agg = aggregate([r["trajectory"] for r in base], [r["passed"] for r in base])
    assert agg["n"] == len(base)
    assert 0.0 <= agg["pass_rate"] <= 1.0
