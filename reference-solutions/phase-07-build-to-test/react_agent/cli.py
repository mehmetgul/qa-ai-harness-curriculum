"""CLI — `react run <task>` drives the ReAct agent on a sample task and prints the
trajectory (Thought/Action/Observation per step) plus the judge's verdict.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .agent import ReActAgent
from .judge import grade
from .llm import MockLLM
from .tasks import find_task, load_tasks


def _print_trajectory(traj) -> None:
    for i, s in enumerate(traj.steps):
        print(f"  step {i}")
        if s.thought:
            print(f"    thought: {s.thought}")
        if s.action:
            print(f"    action:  {s.action}[{s.action_input}]")
        print(f"    observation: {s.observation}")
    print(f"  final: {traj.final_answer!r}  (stop_reason={traj.stop_reason})")


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows cp1252 vs emoji
    except Exception:
        pass

    p = argparse.ArgumentParser(prog="react", description="A tiny ReAct agent + judge.")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the agent on a sample task")
    r.add_argument("task", help="task text, e.g. 'what is 6 times 7?'")
    r.add_argument("--tasks", default="data/tasks.json")
    args = p.parse_args(argv)

    if args.cmd == "run":
        tasks = load_tasks(args.tasks)
        task = find_task(tasks, args.task)
        if task is None:
            task = tasks[0]
            print(f"(no scripted task matched {args.task!r}; running sample {task.id!r})")

        agent = ReActAgent(MockLLM(task.policy_id))
        traj = agent.run(task.question, policy_id=task.policy_id)
        verdict = grade(traj, task.expected, task.ideal_steps, task.ideal_tool)

        print(f"🤖 task {task.id!r}: {task.question}")
        _print_trajectory(traj)
        mark = "✅" if verdict["end_state_pass"] else "❌"
        print(f"⚖️  verdict: {mark} end_state={verdict['verdict']} "
              f"efficiency={verdict['efficiency']:.2f} "
              f"steps={verdict['step_count']} tools={verdict['tools_used']}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
