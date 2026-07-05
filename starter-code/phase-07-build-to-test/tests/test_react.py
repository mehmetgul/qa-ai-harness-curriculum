"""Starter tests — cover the layers that are already DONE.

The two TODOs (ReActAgent.run loop, judge.efficiency_score) are exercised by the
reference-solution tests, not here. These prove the tools, the scripted MockLLM, the
Trajectory model, and the deterministic end-state check all work — so once you fill the
loop + the efficiency formula, the story falls out.
"""
from pathlib import Path

from react_agent.agent import ReActAgent, Step, Trajectory
from react_agent.judge import check_end_state, grade
from react_agent.llm import MockLLM
from react_agent.tasks import Task, find_task, load_tasks
from react_agent.tools import calculator, run_tool, search

TASKS = Path(__file__).resolve().parent.parent / "data" / "tasks.json"


# --- tools -----------------------------------------------------------------------------

def test_calculator_evaluates():
    assert calculator("6*7") == "42"
    assert calculator("2 + 3 * 4") == "14"
    assert calculator("-5 + 10") == "5"


def test_calculator_bad_expression_is_error_string():
    out = calculator("6 *")          # syntax error -> DATA, not a raised exception
    assert out.startswith("Error:")


def test_search_hits_and_misses():
    assert search("capital of France") == "Paris"
    assert search("the capital of Japan please") == "Tokyo"
    assert search("who won the 1998 world cup").startswith("Error:")


def test_run_tool_unknown_tool_is_captured():
    assert run_tool("frobnicate", "stuff").startswith("Error: unknown tool")


# --- scripted MockLLM ------------------------------------------------------------------

def test_mockllm_advances_by_observation_count():
    llm = MockLLM("mult_direct")
    # 0 observations so far -> first scripted step (the calculator action)
    assert "calculator[6*7]" in llm.complete("Task: x\n")
    # 1 observation -> second scripted step (the Final)
    assert "Final: 42" in llm.complete("Task: x\nObservation: 42")


# --- Trajectory model ------------------------------------------------------------------

def test_trajectory_roundtrip_and_helpers():
    traj = Trajectory(
        task="q", final_answer="42", success=True, stop_reason="final",
        steps=[Step(action="search", observation="Error: none"),
               Step(action="calculator", action_input="6*7", observation="42")],
    )
    assert traj.step_count() == 2
    assert traj.tools_used() == ["search", "calculator"]
    assert traj.used_tool("calculator") is True
    # pydantic (de)serialises cleanly — the judge grades this object
    assert Trajectory.model_validate_json(traj.model_dump_json()).final_answer == "42"


# --- deterministic end-state check (the DONE half of the judge) ------------------------

def test_end_state_check():
    good = Trajectory(final_answer="the answer is 42")
    bad = Trajectory(final_answer="no idea")
    assert check_end_state(good, "42") is True
    assert check_end_state(bad, "42") is False


def test_grade_reports_end_state_pass():
    traj = Trajectory(final_answer="42", success=True,
                      steps=[Step(action="calculator", action_input="6*7", observation="42")])
    verdict = grade(traj, "42", ideal_steps=1, ideal_tool="calculator")
    assert verdict["end_state_pass"] is True
    assert verdict["verdict"] == "pass"


# --- dataset ---------------------------------------------------------------------------

def test_tasks_load_and_match():
    tasks = load_tasks(TASKS)
    assert len(tasks) == 3
    assert find_task(tasks, "what is 6 times 7?").id == "mult"


# --- agent placeholder does not crash (loop is the TODO) -------------------------------

def test_agent_run_returns_a_trajectory():
    traj = ReActAgent(MockLLM("mult_direct")).run("What is 6 times 7?")
    assert isinstance(traj, Trajectory)
