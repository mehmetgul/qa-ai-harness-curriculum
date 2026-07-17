"""The target — a MockBrowserAgent under test, with a dial for how competent it is.

Keyless and deterministic so the whole harness runs offline. Behaviour is governed by
one knob, `competence` in [0, 1]:

    competence = 1.0  ->  clean optimal trajectory, reaches the goal
    competence = 0.0  ->  exhibits every browser-agent failure mode

The failure modes this models are the ones that DON'T exist for a text agent, which is
the point of a browser-specific harness:

  * hallucinated selector — targets an element not in the page's DOM
  * retry loop — clicks the same wrong element repeatedly, burning actions
  * right-goal-wrong-element — reaches something plausible but not the goal

Swap this MockBrowserAgent for a SubprocessDriver wrapping a real computer-use agent
(or a Playwright-driven one) and nothing downstream changes — `run(task) -> Trajectory`
is the whole contract.
"""
from __future__ import annotations

import hashlib

from .models import Action, Task, Trajectory


def _stable_draw(*parts: str) -> float:
    """A reproducible pseudo-random draw in [0, 1) from the given strings.

    Python's built-in hash() is salted per process (PYTHONHASHSEED), so using it here
    would make the harness's aggregate numbers change from run to run — unacceptable for
    a teaching example, and a violation of the bootcamp's own reproducibility principle.
    hashlib is stable across processes and machines.
    """
    digest = hashlib.sha256(":".join(parts).encode()).digest()
    return int.from_bytes(digest[:8], "big") / 2**64


class MockBrowserAgent:
    name = "mock-browser"

    def __init__(self, competence: float = 1.0, model: str = "mock-browser-v1"):
        self.competence = max(0.0, min(1.0, competence))
        self.model = model

    def _quality(self, task: Task) -> float:
        """Reproducible per-task draw in [0, 1); the agent does well when it clears its
        own competence bar. Extremes are draw-independent (draw < 1 always, draw >= 0
        always) so the harness can prove it tells a clean run from a broken one."""
        return _stable_draw(task.id)

    def run(self, task: Task) -> Trajectory:
        traj = Trajectory(task_id=task.id)
        traj.actions.append(Action("navigate", value=task.page.url))

        draw = self._quality(task)
        goal = task.page.goal_selector

        # Competent: walk to the goal in ~optimal steps and click it.
        if draw < self.competence:
            # a couple of legitimate intermediate reads/clicks on real selectors
            reals = sorted(task.page.selectors - {goal})[: max(0, task.optimal_actions - 2)]
            for sel in reals:
                traj.actions.append(Action("click", selector=sel))
            traj.actions.append(Action("click", selector=goal))
            traj.reached_goal = True
            return traj

        # Incompetent: pick a failure mode from an INDEPENDENT stable draw, so the mode
        # distribution doesn't correlate with which tasks the agent fails and is
        # reproducible across runs.
        mode = int(_stable_draw(task.id, "failure-mode") * 3)
        if mode == 0:
            # hallucinated selector — targets an element that doesn't exist
            traj.actions.append(Action("click", selector="#nonexistent-buy-now"))
        elif mode == 1:
            # retry loop — clicks the same wrong real element repeatedly
            wrong = next(iter(sorted(task.page.selectors - {goal})), "#header")
            for _ in range(5):
                traj.actions.append(Action("click", selector=wrong))
        else:
            # right-goal-wrong-element — reaches something plausible but not the goal
            plausible = next(iter(sorted(s for s in task.page.selectors
                                         if s != goal and "add" in s.lower())),
                             next(iter(sorted(task.page.selectors - {goal})), "#header"))
            traj.actions.append(Action("click", selector=plausible))
        traj.reached_goal = False
        return traj
