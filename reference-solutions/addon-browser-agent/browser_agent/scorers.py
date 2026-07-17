"""Scorers for a browser-agent trajectory.

Three numbers, and the second and third are the browser-specific ones a plain LLM eval
can't produce:

  * task_success       — did it reach the goal state? (end-state, as always)
  * action_efficiency  — how many actions vs the optimal? (trajectory)
  * selector_validity  — what fraction of its clicks targeted elements that EXIST?

selector_validity is the one worth internalizing. A low value means the agent is
hallucinating UI — inventing buttons — which is invisible to any harness that only
checks the final answer, and is the dominant failure mode of computer-use agents in
2026. You can only catch it by scoring the action sequence against the real DOM.
"""
from __future__ import annotations

from typing import Dict, List

from .models import Task, Trajectory


def score_trajectory(task: Task, traj: Trajectory) -> Dict:
    clicks = [a for a in traj.actions if a.verb in ("click", "type", "submit") and a.selector]
    n_actions = len(traj.actions)

    # selector validity: fraction of targeted selectors that exist in the DOM fixture.
    if clicks:
        valid = sum(1 for a in clicks if a.selector in task.page.selectors)
        selector_validity = valid / len(clicks)
    else:
        selector_validity = 1.0  # navigate-only; nothing to hallucinate

    # efficiency: 1.0 if at or under optimal, decaying as excess actions pile up.
    # A retry loop tanks this even when the agent never reaches the goal.
    excess = max(0, n_actions - task.optimal_actions)
    action_efficiency = task.optimal_actions / (task.optimal_actions + excess)

    # retry-loop detector: same selector clicked 3+ times in a row is a stuck agent.
    hallucinated = [a.selector for a in clicks if a.selector not in task.page.selectors]

    return {
        "task_id": task.id,
        "task_success": bool(traj.reached_goal),
        "action_count": n_actions,
        "action_efficiency": round(action_efficiency, 3),
        "selector_validity": round(selector_validity, 3),
        "hallucinated_selectors": hallucinated,
        "stuck_in_loop": _has_loop(clicks),
    }


def _has_loop(clicks: List) -> bool:
    """True if any selector is clicked 3+ times consecutively (a stuck agent)."""
    run_len = 1
    for i in range(1, len(clicks)):
        if clicks[i].selector == clicks[i - 1].selector:
            run_len += 1
            if run_len >= 3:
                return True
        else:
            run_len = 1
    return False


def aggregate(results: List[Dict]) -> Dict:
    n = len(results)
    if n == 0:
        return {"n": 0}
    return {
        "n": n,
        "success_rate": sum(r["task_success"] for r in results) / n,
        "mean_efficiency": round(sum(r["action_efficiency"] for r in results) / n, 3),
        "mean_selector_validity": round(sum(r["selector_validity"] for r in results) / n, 3),
        "hallucination_rate": round(
            sum(1 for r in results if r["hallucinated_selectors"]) / n, 3),
        "stuck_rate": round(sum(1 for r in results if r["stuck_in_loop"]) / n, 3),
    }
