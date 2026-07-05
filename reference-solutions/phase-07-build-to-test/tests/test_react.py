"""Reference tests — the DONE layers plus the two solved TODOs (the ReAct loop and the
efficiency score) and the end-to-end story: same answer, different trajectory, different
process score.
"""
from pathlib import Path

import pytest

from react_agent.agent import ReActAgent, Step, Trajectory
from react_agent.judge import (STEP_PENALTY, check_end_state, efficiency_score, grade,
                               judge_answer)
from react_agent.llm import MockLLM
from react_agent.tasks import Task, find_task, load_tasks
from react_agent.tools import calculator, run_tool, search

TASKS = Path(__file__).resolve().parent.parent / "data" / "tasks.json"


# --- tools -----------------------------------------------------------------------------

def test_calculator_evaluates():
    assert calculator("6*7") == "42"
    assert calculator("2 + 3 * 4") == "14"
    assert calculator("-5 + 10") == "5"
    assert calculator("2 ** 10") == "1024"


def test_calculator_bad_expression_is_error_string():
    assert calculator("6 *").startswith("Error:")
    assert calculator("__import__('os')").startswith("Error:")  # no builtins / no eval


def test_search_hits_and_misses():
    assert search("capital of France") == "Paris"
    assert search("the capital of Japan please") == "Tokyo"
    assert search("who won the 1998 world cup").startswith("Error:")


def test_run_tool_unknown_tool_is_captured():
    assert run_tool("frobnicate", "stuff").startswith("Error: unknown tool")


# --- scripted MockLLM ------------------------------------------------------------------

def test_mockllm_advances_by_observation_count():
    llm = MockLLM("mult_direct")
    assert "calculator[6*7]" in llm.complete("Task: x\n")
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
    assert Trajectory.model_validate_json(traj.model_dump_json()).final_answer == "42"


# --- deterministic end-state check -----------------------------------------------------

def test_end_state_check():
    assert check_end_state(Trajectory(final_answer="the answer is 42"), "42") is True
    assert check_end_state(Trajectory(final_answer="no idea"), "42") is False


def test_tasks_load_and_match():
    tasks = load_tasks(TASKS)
    assert len(tasks) == 3
    assert find_task(tasks, "what is 6 times 7?").id == "mult"          # exact wins
    assert find_task(tasks, "capital of France").id == "france"


# --- solved TODO #1: the ReAct loop ----------------------------------------------------

def test_agent_solves_calculator_task_directly():
    traj = ReActAgent(MockLLM("mult_direct")).run("What is 6 times 7?")
    assert traj.success is True
    assert traj.stop_reason == "final"
    assert traj.final_answer == "42"
    assert traj.step_count() == 1                # one tool step, then Final
    assert traj.used_tool("calculator")


def test_agent_solves_search_task():
    traj = ReActAgent(MockLLM("france_direct")).run("What is the capital of France?")
    assert traj.final_answer == "Paris"
    assert traj.tools_used() == ["search"]


def test_agent_wanders_more_steps_same_answer():
    traj = ReActAgent(MockLLM("mult_wander")).run("What is 6 times 7?")
    assert traj.final_answer == "42"             # same right answer...
    assert traj.step_count() == 3                # ...but three steps
    assert traj.tools_used() == ["search", "search", "calculator"]
    # the two dead-end searches came back as Error strings (captured, not raised)
    assert traj.steps[0].observation.startswith("Error:")


def test_unknown_tool_and_bad_args_are_captured_not_raised():
    script = ["Thought: try a made-up tool.\nAction: frobnicate[stuff]",
              "Thought: give up.\nFinal: done"]
    traj = ReActAgent(MockLLM("x", script=script)).run("q")
    assert traj.steps[0].observation.startswith("Error: unknown tool")
    assert traj.success is True                  # the loop survived and finished


def test_unparseable_step_is_captured():
    script = ["I am just rambling with no action at all.", "Thought: ok.\nFinal: 7"]
    traj = ReActAgent(MockLLM("x", script=script)).run("q")
    assert "could not parse" in traj.steps[0].observation


def test_budget_cutoff_when_never_final():
    script = ["Thought: loop.\nAction: calculator[1+1]"] * 5   # never emits Final
    traj = ReActAgent(MockLLM("x", script=script), max_steps=3).run("q")
    assert traj.success is False
    assert traj.stop_reason == "budget"
    assert traj.step_count() == 3


# --- solved TODO #2: the efficiency score ----------------------------------------------

def test_efficiency_high_for_direct_low_for_wander():
    direct = ReActAgent(MockLLM("mult_direct")).run("What is 6 times 7?")
    wander = ReActAgent(MockLLM("mult_wander")).run("What is 6 times 7?")
    eff_direct = efficiency_score(direct, True, ideal_steps=1, ideal_tool="calculator")
    eff_wander = efficiency_score(wander, True, ideal_steps=1, ideal_tool="calculator")
    assert eff_direct == 1.0
    assert eff_wander == pytest.approx(1.0 - STEP_PENALTY * 2)   # 3 steps, 2 over ideal
    assert eff_direct > eff_wander


def test_wrong_answer_scores_zero_efficiency():
    traj = Trajectory(final_answer="41", steps=[Step(action="calculator", observation="41")])
    assert efficiency_score(traj, correct=False, ideal_steps=1, ideal_tool="calculator") == 0.0


def test_wrong_tool_penalised():
    # correct answer but the ideal tool (calculator) was never used
    traj = Trajectory(final_answer="42", steps=[Step(action="search", observation="42")])
    eff = efficiency_score(traj, True, ideal_steps=1, ideal_tool="calculator")
    assert eff == pytest.approx(1.0 - 0.4)      # WRONG_TOOL_PENALTY


# --- the full verdict + fuzzy judge path -----------------------------------------------

def test_grade_end_to_end_story():
    tasks = {t.id: t for t in load_tasks(TASKS)}
    direct = ReActAgent(MockLLM("mult_direct")).run(tasks["mult"].question)
    wander = ReActAgent(MockLLM("mult_wander")).run(tasks["mult_wander"].question)
    vd = grade(direct, tasks["mult"].expected, tasks["mult"].ideal_steps, tasks["mult"].ideal_tool)
    vw = grade(wander, tasks["mult_wander"].expected,
               tasks["mult_wander"].ideal_steps, tasks["mult_wander"].ideal_tool)
    assert vd["verdict"] == "pass" and vw["verdict"] == "pass"   # both correct
    assert vd["efficiency"] > vw["efficiency"]                    # process score separates them


def test_judge_answer_with_injected_fn():
    # keyless: a fake judge that says "correct" iff the expected string is present.
    def fake(prompt: str) -> str:
        expected = prompt.split("EXPECTED ANSWER:")[1].split("AGENT ANSWER:")[0].strip()
        answer = prompt.split("AGENT ANSWER:")[1].split("Is the agent")[0]
        return '{"correct": true}' if expected in answer else '{"correct": false}'
    assert judge_answer("q", "the answer is 42", "42", judge_fn=fake)["correct"] is True
    assert judge_answer("q", "no idea", "42", judge_fn=fake)["correct"] is False
