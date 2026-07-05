"""Green on a clean clone (pydantic + pytest). Tests trace/capture/driver/replay plumbing.
Your lab: implement SubprocessDriver.run + otel.to_otel_spans, and add tests for them.
"""
from pathlib import Path

from agent_capture.capture import StepClock, TraceBuilder
from agent_capture.driver import MockDriver
from agent_capture.replay import efficiency_score, replay, used_tool
from agent_capture.trace import SpanKind, Trace

EXAMPLE = Path(__file__).resolve().parent.parent / "data" / "example-trace.json"


def test_mock_driver_produces_a_trace():
    t = MockDriver(tool="search").run("What is 6 times 7?")
    assert t.turn_count() == 2                 # plan + answer (llm spans)
    assert len(t.tool_calls()) == 1
    assert t.used_tool("search")
    assert t.total_tokens() == 100
    assert t.success is True


def test_capture_deterministic_timings():
    b = TraceBuilder("t1", "task", clock=StepClock(step=100))
    with b.span("plan", SpanKind.llm, tokens=10):
        pass
    with b.span("act", SpanKind.tool):
        pass
    trace = b.finish("done", success=True)
    assert [s.duration_ms for s in trace.spans] == [100.0, 100.0]
    assert trace.total_ms() == 200.0


def test_trace_roundtrip(tmp_path):
    t = MockDriver().run("hi")
    p = tmp_path / "t.json"
    t.save(p)
    assert Trace.load(p) == t


def test_replay_scores_saved_trace_without_agent():
    trace = Trace.load(EXAMPLE)
    assert replay(trace, lambda tr: tr.turn_count()) == 2
    assert 0.0 < efficiency_score(trace) <= 1.0
    assert used_tool(trace, "search")
