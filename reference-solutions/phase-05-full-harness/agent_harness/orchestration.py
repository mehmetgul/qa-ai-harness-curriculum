"""Layer 5 — Orchestration. Run the task×arm×seed grid with a budget and retries.

Two lessons live here:
  BudgetTracker — check BEFORE the call, or you've already spent the money.
  retry policy  — retry TRANSIENT infra errors (rate-limit/network); NEVER retry a
                  LOGIC error (a tool failure, a wrong answer). Retrying logic errors is
                  the single most common way to silently corrupt eval numbers.

Results are appended to a JSONL file line-by-line (flushed) so a crash never loses the batch.
This runner is synchronous for clarity; real ones add bounded async parallelism.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

from .arms import Arm
from .driver import AgentDriver
from .scorers.end_state import score_end_state
from .scorers.trajectory import compute_trajectory
from .tasks import Task


class TransientError(Exception):
    """Infra noise — rate limit, network blip, 5xx. Safe to retry."""


class LogicError(Exception):
    """The experiment result — tool failed, agent errored. Do NOT retry."""


class BudgetTracker:
    def __init__(self, max_usd: float):
        self.max = max_usd
        self.spent = 0.0

    def add(self, usd: float) -> None:
        self.spent += usd

    @property
    def exceeded(self) -> bool:
        return self.spent >= self.max


def run_one(task: Task, arm: Arm, driver: AgentDriver, seed: int = 0,
            model: Optional[str] = None, max_retries: int = 1) -> Dict:
    """Drive one run, score it, return a flat result row. Errors are captured as data.

    Retry policy: retry ONLY a TransientError (infra noise). A LogicError — or any run that
    produced a Trace, even a wrong answer — is the experiment result and is never retried.
    """
    trace = None
    last_err = None
    # Bind explicitly rather than relying on the loop variable surviving the `break`.
    # `attempt` leaking out of a for-loop happens to work, but it makes the success
    # path silently depend on the loop having run at least once — and "attempts" is a
    # number that ends up in your published results. Count it on purpose.
    attempts = 0
    for _ in range(max_retries + 1):
        attempts += 1
        try:
            trace = driver.run(task.id, task.prompt, arm, model=model, seed=seed)
            break
        except TransientError as e:
            last_err = f"{type(e).__name__}: {e}"
            continue  # transient — try again
        except Exception as e:  # noqa: BLE001 - logic error / captured as data, do NOT retry
            return {"task_id": task.id, "arm": arm.name, "seed": seed,
                    "error": f"{type(e).__name__}: {e}", "attempts": attempts}

    if trace is None:
        return {"task_id": task.id, "arm": arm.name, "seed": seed,
                "error": last_err, "attempts": attempts}

    traj = compute_trajectory(trace)
    end = score_end_state(task, trace) if task.end_state_check else None

    # Preserve a None verdict. `bool(None)` is False, so coercing here would relabel
    # "this row was never scored" as "the agent got it wrong" — silently, and in the
    # direction that makes your treatment look worse. Unscored is its own state.
    passed = None
    if end is not None and end.get("passed") is not None:
        passed = bool(end["passed"])

    return {
        "task_id": task.id, "arm": arm.name, "seed": seed, "model": trace.model,
        "trajectory": traj,
        "passed": passed,
        "error": end.get("error") if end else None,
        "attempts": attempts,
    }


def run_grid(tasks: List[Task], arms: List[Arm], seeds: List[int],
             driver: AgentDriver, budget: BudgetTracker,
             results_path: Path, model: Optional[str] = None) -> List[Dict]:
    """Plan the full grid, run it, append each result to `results_path` (JSONL)."""
    grid = [(t, a, s) for t in tasks for a in arms for s in seeds]
    out: List[Dict] = []
    with Path(results_path).open("w", encoding="utf-8") as f:
        for task, arm, seed in grid:
            if budget.exceeded:
                row = {"task_id": task.id, "arm": arm.name, "seed": seed, "skipped": True,
                       "reason": "budget_exceeded"}
            else:
                row = run_one(task, arm, driver, seed=seed, model=model)
                if row.get("trajectory"):
                    budget.add(row["trajectory"]["cost_usd"])
            f.write(json.dumps(row) + "\n")
            f.flush()
            out.append(row)
    return out
