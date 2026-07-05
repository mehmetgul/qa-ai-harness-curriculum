"""Reference-solution tests. Green with no API keys and no provider SDKs installed
(the real clients are lazy-imported and only touched on a real call).
"""
from provider_compare.compare import cheapest, fastest, run_comparison
from provider_compare.providers import FakeProvider, OpenAIProvider, cost_usd


def test_fake_providers_run_without_keys():
    results = run_comparison([FakeProvider("a"), FakeProvider("b")], "hello there")
    assert len(results) == 2
    assert all(r.ok for r in results)
    assert all(r.completion_tokens > 0 for r in results)


def test_cost_calculation():
    # gpt-4o-mini: $0.15 / 1M input, $0.60 / 1M output
    assert cost_usd("gpt-4o-mini", 1_000_000, 0) == 0.15
    assert round(cost_usd("gpt-4o-mini", 0, 1_000_000), 4) == 0.60
    assert cost_usd("unknown-model", 1000, 1000) == 0.0


def test_real_provider_without_keys_is_captured_not_raised():
    # No SDK / no key -> the run loop records the error as data instead of crashing.
    results = run_comparison([OpenAIProvider("gpt-4o-mini")], "hi")
    assert len(results) == 1
    assert not results[0].ok


def test_summaries_pick_ok_results():
    results = run_comparison([FakeProvider("a"), FakeProvider("b")], "x")
    assert fastest(results) is not None
    assert cheapest(results) is not None
