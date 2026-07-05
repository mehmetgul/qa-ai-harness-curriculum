"""Green on a clean clone — you only need pydantic + pytest installed.

The scaffold ships these passing so `pytest` proves the plumbing works before you
implement the real providers. Your lab job: keep these green while you fill in the TODOs.
"""
from provider_compare.compare import fastest, run_comparison
from provider_compare.providers import FakeProvider, OpenAIProvider


def test_fake_providers_run_without_keys():
    results = run_comparison([FakeProvider("a"), FakeProvider("b")], "hello there")
    assert len(results) == 2
    assert all(r.ok for r in results)
    assert all(r.completion_tokens > 0 for r in results)


def test_unimplemented_provider_is_captured_not_raised():
    # The harness must record a stub's failure as data, not crash the whole run.
    results = run_comparison([OpenAIProvider("gpt-4o-mini")], "hi")
    assert len(results) == 1
    assert not results[0].ok


def test_fastest_picks_an_ok_result():
    results = run_comparison([FakeProvider("a")], "x")
    assert fastest(results) is not None
