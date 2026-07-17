"""Reference tests — the harness tells a competent browser agent from a broken one,
and the browser-specific scorers (selector validity, stuck-loop) actually fire.

The two solved TODOs from the starter:
  1. selector_validity in scorers.score_trajectory
  2. the stuck-in-loop detector (_has_loop)
"""
from browser_agent.dataset import load_tasks
from browser_agent.scorers import aggregate, score_trajectory, _has_loop
from browser_agent.target import MockBrowserAgent
from browser_agent.models import Action, Page, Task, Trajectory


def _run(competence):
    tasks = load_tasks()
    agent = MockBrowserAgent(competence=competence)
    return [score_trajectory(t, agent.run(t)) for t in tasks]


def test_competent_agent_succeeds_cleanly():
    summary = aggregate(_run(1.0))
    assert summary["success_rate"] == 1.0
    assert summary["mean_selector_validity"] == 1.0
    assert summary["hallucination_rate"] == 0.0
    assert summary["stuck_rate"] == 0.0


def test_broken_agent_exhibits_browser_failure_modes():
    summary = aggregate(_run(0.0))
    assert summary["success_rate"] == 0.0
    # the browser-specific signals must actually surface — that's the whole point
    assert summary["hallucination_rate"] > 0.0
    assert summary["stuck_rate"] > 0.0
    assert summary["mean_selector_validity"] < 1.0


def test_reproducible_across_runs():
    """Stable hashing: the aggregate must be identical run to run, or the numbers lie."""
    assert aggregate(_run(0.0)) == aggregate(_run(0.0))


def test_selector_validity_catches_hallucination():
    """A click on a selector absent from the DOM must lower validity — the headline
    scorer, because a text-only eval cannot see a hallucinated button."""
    page = Page(url="u", selectors=frozenset({"#real"}), goal_selector="#real")
    task = Task(id="t", prompt="p", page=page, optimal_actions=1)
    traj = Trajectory(task_id="t", actions=[
        Action("click", selector="#real"),
        Action("click", selector="#ghost"),   # hallucinated
    ], reached_goal=True)
    r = score_trajectory(task, traj)
    assert r["selector_validity"] == 0.5
    assert r["hallucinated_selectors"] == ["#ghost"]


def test_stuck_loop_detector():
    """3+ consecutive clicks on the same selector is a stuck agent."""
    same = [Action("click", selector="#x") for _ in range(3)]
    assert _has_loop(same) is True
    alternating = [Action("click", selector="#x"), Action("click", selector="#y"),
                   Action("click", selector="#x")]
    assert _has_loop(alternating) is False


def test_navigate_only_trajectory_is_not_penalized_for_validity():
    page = Page(url="u", selectors=frozenset({"#g"}), goal_selector="#g")
    task = Task(id="t", prompt="p", page=page, optimal_actions=1)
    traj = Trajectory(task_id="t", actions=[Action("navigate", value="u")])
    assert score_trajectory(task, traj)["selector_validity"] == 1.0
