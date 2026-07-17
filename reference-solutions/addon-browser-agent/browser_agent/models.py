"""Shared data shapes: a web task, a DOM fixture, and one agent action.

A browser/computer-use agent is just an agent whose tools act on a page. So the eval is
the same shape you built in Phase 5 — task in, trajectory out, score the trajectory —
but the trajectory is a sequence of DOM ACTIONS, and the environment is a DOM the agent
can get wrong. That "can get wrong" is the whole reason this addon exists: text agents
can't hallucinate a button that isn't there. Browser agents do it constantly.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class Action:
    """One step in a browser agent's trajectory.

    verb is one of: navigate, click, type, read, submit.
    selector is the element the action targets (None for navigate).
    """

    verb: str
    selector: Optional[str] = None
    value: Optional[str] = None   # text typed, or URL navigated to


@dataclass(frozen=True)
class Page:
    """A minimal DOM fixture: which selectors exist, and the goal state.

    `selectors` is the set of elements that actually exist on the page. An agent that
    targets anything outside this set has hallucinated — the single most common browser
    agent failure, and one a text-only harness has no way to represent.
    """

    url: str
    selectors: frozenset[str]
    # The action(s) that constitute task success, e.g. clicking '#checkout'.
    goal_selector: str


@dataclass(frozen=True)
class Task:
    id: str
    prompt: str
    page: Page
    # The shortest correct trajectory length — the yardstick for efficiency scoring.
    optimal_actions: int
    category: str = "web"


@dataclass
class Trajectory:
    """What the agent did. The unit of scoring."""

    task_id: str
    actions: list[Action] = field(default_factory=list)
    reached_goal: bool = False
