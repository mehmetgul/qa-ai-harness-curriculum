"""Browser / computer-use agent test harness (reference solution).

Tests an agent that acts on a web page. The interesting scorers are the browser-specific
ones — selector_validity (is the agent clicking buttons that exist, or hallucinating
UI?) and the stuck-in-loop detector — which no text-only eval can produce.
"""
from .models import Action, Page, Task, Trajectory
from .scorers import aggregate, score_trajectory
from .target import MockBrowserAgent

__all__ = [
    "Action", "Page", "Task", "Trajectory",
    "MockBrowserAgent", "score_trajectory", "aggregate",
]
