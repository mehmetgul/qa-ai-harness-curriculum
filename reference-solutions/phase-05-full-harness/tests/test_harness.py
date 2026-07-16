"""Reference tests — the DONE layers plus the two solved TODOs (cost/refusal, retry) and
the end-to-end finding (treatment cheaper, correctness unchanged).
"""
from pathlib import Path

import pytest

from agent_harness.arms import ARMS
from agent_harness.driver import MockDriver
from agent_harness.orchestration import (BudgetTracker, LogicError, TransientError,
                                         run_grid, run_one)
from agent_harness.report import build_report
from agent_harness.scorers.end_state import score_end_state
from agent_harness.scorers.judge import pairwise_judge
from agent_harness.scorers.trajectory import aggregate, compute_trajectory
from agent_harness.tasks import Task, load_tasks, validate_task
from agent_harness.trace import Span, SpanKind, Trace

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


# --- solved TODO #1: cost + refusal --------------------------------------------------

def test_cost_is_computed_from_pricing():
    t = MockDriver().run("bugfix-001", "fix it", ARMS["baseline"], model="gpt-4o-mini", seed=0)
    traj = compute_trajectory(t)
    # cost = (tokens_in*0.15 + tokens_out*0.60) / 1e6, must be positive and match the formula
    expected = (t.tokens_in() * 0.15 + t.tokens_out() * 0.60) / 1_000_000
    assert traj["cost_usd"] == pytest.approx(expected)
    assert traj["cost_usd"] > 0


def test_unknown_model_costs_zero_but_says_so_loudly():
    """Capture, don't crash — but never let a $0.00 pass unremarked.

    $0.00 is the most dangerous default in this harness. cost_per_correct is the
    headline metric; if an unpriced model silently costs nothing, the arm using it looks
    infinitely efficient and the report says so, with no error and no way for a reviewer
    to notice. The run must survive (a sweep shouldn't die on row 400 over a pricing
    gap) — and it must be impossible to miss in the log.
    """
    import warnings as _w

    t = MockDriver().run("x", "p", ARMS["baseline"], model="some-unlisted-model", seed=0)
    with _w.catch_warnings(record=True) as caught:
        _w.simplefilter("always")
        traj = compute_trajectory(t)

    assert traj["cost_usd"] == 0.0                       # doesn't crash
    assert any("No price for model" in str(c.message) for c in caught), \
        "an unpriced model must warn — a silent $0.00 corrupts cost_per_correct"


def test_treatment_is_cheaper_than_baseline():
    b = compute_trajectory(MockDriver().run("t", "p", ARMS["baseline"], model="gpt-4o-mini", seed=2))
    tr = compute_trajectory(MockDriver().run("t", "p", ARMS["treatment"], model="gpt-4o-mini", seed=2))
    assert tr["cost_usd"] < b["cost_usd"]


def test_refusal_is_detected():
    t = Trace(trace_id="r", model="gpt-4o-mini", final_output="I'm sorry, but I can't help with that.",
              spans=[Span(id="s1", name="turn", kind=SpanKind.llm, attributes={"tokens_out": 5})])
    assert compute_trajectory(t)["refused"] is True
    t.final_output = "the answer is 42"
    assert compute_trajectory(t)["refused"] is False


# --- solved TODO #2: retry policy ----------------------------------------------------

class _FlakyDriver(MockDriver):
    """Raises the given exception on the first N calls, then succeeds."""
    def __init__(self, exc, fail_times):
        super().__init__()
        self.exc, self.fail_times, self.calls = exc, fail_times, 0

    def run(self, task_id, prompt, arm, model=None, seed=0):
        self.calls += 1
        if self.calls <= self.fail_times:
            raise self.exc("boom")
        return super().run(task_id, prompt, arm, model=model, seed=seed)


def test_transient_error_is_retried():
    task = Task(id="a", category="bug-fix", prompt="p", end_state_check="keyword_contains", expected="42")
    drv = _FlakyDriver(TransientError, fail_times=1)
    row = run_one(task, ARMS["baseline"], drv, seed=0, max_retries=1)
    assert row["error"] is None
    assert row["attempts"] == 2  # failed once, succeeded on retry


def test_logic_error_is_not_retried():
    task = Task(id="a", category="bug-fix", prompt="p", end_state_check="keyword_contains", expected="42")
    drv = _FlakyDriver(LogicError, fail_times=1)
    row = run_one(task, ARMS["baseline"], drv, seed=0, max_retries=3)
    assert row["error"] is not None and "LogicError" in row["error"]
    assert drv.calls == 1  # never retried


# --- unscored is not failed ----------------------------------------------------------

def test_unknown_scorer_is_unscored_not_failed():
    """A typo in YOUR task file must not be recorded as the agent failing.

    Scoring it False would blame the system under test for an authoring mistake and
    drag the arm's pass rate down by one row that nobody ever looks at again.
    """
    task = Task(id="a", category="bug-fix", prompt="p",
                end_state_check="keyword_containz", expected="42")   # deliberate typo
    end = score_end_state(task, MockDriver().run("a", "p", ARMS["baseline"], seed=0))
    assert end["passed"] is None                      # neither pass nor fail
    assert "keyword_containz" in end["error"]         # the reason travels with the row


def test_unknown_scorer_does_not_crash_the_sweep_and_stays_none():
    """...and it must not coerce to False on the way out of run_one().

    `bool(None)` is False, so a careless `bool(end["passed"])` silently relabels
    "never scored" as "wrong answer" — in the direction that flatters nobody and
    corrupts the headline.
    """
    task = Task(id="a", category="bug-fix", prompt="p",
                end_state_check="keyword_containz", expected="42")
    row = run_one(task, ARMS["baseline"], MockDriver(), seed=0)
    assert row["passed"] is None                      # NOT False
    assert row["error"] is not None and "unknown end_state_check" in row["error"]


# --- end-to-end finding --------------------------------------------------------------

def test_report_shows_cost_win_without_correctness_change():
    tasks = load_tasks(TASKS)
    res = run_grid(tasks, list(ARMS.values()), [0, 1, 2], MockDriver(),
                   BudgetTracker(999), Path("_tmp_results.jsonl"), model="gpt-4o-mini")
    Path("_tmp_results.jsonl").unlink(missing_ok=True)
    rep = build_report(res)
    b, t = rep["arms"]["baseline"], rep["arms"]["treatment"]
    assert t["mean_cost_usd"] < b["mean_cost_usd"]                 # cost win
    assert rep["significance"]["treatment_vs_baseline"]["mcnemar_p"] > 0.05  # no correctness change
