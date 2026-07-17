"""Run the browser-agent harness and print a report. `python -m browser_agent run`."""
from __future__ import annotations

import argparse

from .dataset import load_tasks
from .scorers import aggregate, score_trajectory
from .target import MockBrowserAgent


def run(competence: float) -> dict:
    tasks = load_tasks()
    agent = MockBrowserAgent(competence=competence)
    results = [score_trajectory(t, agent.run(t)) for t in tasks]
    summary = aggregate(results)

    print(f"\nBrowser-agent harness — {summary['n']} tasks, agent competence={competence}")
    print("=" * 60)
    print(f"  task success rate      {summary['success_rate']:.0%}")
    print(f"  mean action efficiency {summary['mean_efficiency']:.2f}")
    print(f"  mean selector validity {summary['mean_selector_validity']:.0%}")
    print(f"  hallucination rate     {summary['hallucination_rate']:.0%}  (clicked a selector that didn't exist)")
    print(f"  stuck-in-loop rate     {summary['stuck_rate']:.0%}  (same wrong element 3+ times)")
    print("\nPer task:")
    for r in results:
        flags = []
        if r["hallucinated_selectors"]:
            flags.append(f"hallucinated {r['hallucinated_selectors']}")
        if r["stuck_in_loop"]:
            flags.append("STUCK LOOP")
        mark = "ok " if r["task_success"] else "FAIL"
        print(f"  [{mark}] {r['task_id']:<18} actions={r['action_count']} "
              f"eff={r['action_efficiency']:.2f} valid={r['selector_validity']:.0%}"
              + (f"  <- {'; '.join(flags)}" if flags else ""))
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="Browser/computer-use agent test harness.")
    ap.add_argument("cmd", choices=["run"], nargs="?", default="run")
    ap.add_argument("--competence", type=float, default=1.0,
                    help="mock agent skill 0..1 (1=clean, 0=every failure mode)")
    args = ap.parse_args()
    run(args.competence)


if __name__ == "__main__":
    main()
