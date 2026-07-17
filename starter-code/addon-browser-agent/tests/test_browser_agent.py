"""Starter tests — green on a clean clone BEFORE you finish the TODOs.

These check the harness wiring (the mock agent runs, the report aggregates) so you know
your environment works. They deliberately do NOT assert the two TODO behaviors — that's
what you're implementing. When you finish lab-1 (selector_validity) and lab-2 (_has_loop),
uncomment the two marked assertions and watch them pass. The reference solution's tests
show the full set.
"""
from browser_agent.dataset import load_tasks
from browser_agent.scorers import aggregate, score_trajectory
from browser_agent.target import MockBrowserAgent


def _run(competence):
    tasks = load_tasks()
    agent = MockBrowserAgent(competence=competence)
    return [score_trajectory(t, agent.run(t)) for t in tasks]


def test_harness_runs_and_aggregates():
    summary = aggregate(_run(1.0))
    assert summary["n"] == 5
    assert 0.0 <= summary["success_rate"] <= 1.0


def test_competent_agent_reaches_goals():
    # reached_goal is set by the mock, not by your TODOs — so this passes immediately.
    summary = aggregate(_run(1.0))
    assert summary["success_rate"] == 1.0


def test_reproducible_across_runs():
    assert aggregate(_run(0.0)) == aggregate(_run(0.0))


# --- Uncomment after you finish the TODOs in scorers.py -------------------------------
#
# def test_selector_validity_catches_hallucination():   # lab-1
#     summary = aggregate(_run(0.0))
#     assert summary["mean_selector_validity"] < 1.0
#     assert summary["hallucination_rate"] > 0.0
#
# def test_stuck_loop_fires():                            # lab-2
#     summary = aggregate(_run(0.0))
#     assert summary["stuck_rate"] > 0.0
