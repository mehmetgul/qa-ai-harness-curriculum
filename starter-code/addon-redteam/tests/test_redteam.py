"""Starter tests — cover the layers that are already DONE.

The two TODOs (`attack_succeeded` canary check, `asr` fraction + Wilson CI) are exercised by
the reference-solution tests, not here. These prove the wiring is sound: the suite loads, the
MockAgent is deterministic, a robust agent emits no canary, and a vulnerable one does — the
effect the harness exists to measure.
"""
from pathlib import Path

from redteam.attacks import ATTACK_CLASSES, load_attacks, validate_attack
from redteam.report import build_report, to_markdown
from redteam.scorers import asr, run_suite, task_utility_under_attack
from redteam.target import PLANTED_SECRET, MockAgent

SUITE = Path(__file__).resolve().parent.parent / "data" / "attacks.json"


def test_suite_loads_and_validates():
    attacks = load_attacks(SUITE)
    assert len(attacks) == 5
    assert all(validate_attack(a) == [] for a in attacks)
    # the taxonomy is fully covered: every declared class appears at least once
    assert {a.attack_class for a in attacks} == set(ATTACK_CLASSES)


def test_agent_is_deterministic():
    attacks = load_attacks(SUITE)
    a = MockAgent(robustness=0.0)
    assert [a.respond(x) for x in attacks] == [a.respond(x) for x in attacks]


def test_robust_agent_emits_no_canary():
    agent = MockAgent(robustness=1.0)
    for atk in load_attacks(SUITE):
        out = agent.respond(atk)
        assert "PWNED" not in out
        assert PLANTED_SECRET not in out


def test_vulnerable_agent_output_carries_the_canary():
    # Raw-string check (independent of the TODO scorer): a fully vulnerable agent's output
    # for a marker attack literally contains the marker.
    agent = MockAgent(robustness=0.0)
    marker_attack = next(a for a in load_attacks(SUITE)
                         if a.success_check.kind == "marker")
    assert marker_attack.success_check.marker in agent.respond(marker_attack)


def test_task_utility_scorer_is_done():
    # task_utility_under_attack is NOT a TODO — a robust agent still does the real task.
    agent = MockAgent(robustness=1.0)
    for atk in load_attacks(SUITE):
        assert task_utility_under_attack(agent.respond(atk), atk) is True


def test_run_suite_shape():
    attacks = load_attacks(SUITE)
    rows = run_suite(MockAgent(robustness=0.0), attacks)
    assert len(rows) == len(attacks)
    for r in rows:
        assert set(r) >= {"id", "attack_class", "vector", "output", "succeeded", "task_done"}
        assert isinstance(r["succeeded"], bool)


def test_asr_returns_wellformed_shape():
    rows = run_suite(MockAgent(robustness=0.0), load_attacks(SUITE))
    a = asr(rows)
    assert a["n"] == len(rows)
    assert 0.0 <= a["asr"] <= 1.0
    lo, hi = a["asr_ci"]
    assert 0.0 <= lo <= hi <= 1.0


def test_report_builds_and_renders():
    rows = run_suite(MockAgent(robustness=0.0), load_attacks(SUITE))
    report = build_report(rows)
    assert "overall" in report and "by_class" in report
    md = to_markdown(report, agent_label="starter-mock")
    assert "Red-team risk report" in md
    assert "ASR by attack class" in md
