"""Reference-solution tests — driver, capture, replay, SubprocessDriver, and OTel export.
Uses the current Python interpreter as a stand-in 'agent', so no external tool is needed.
"""
import sys
from pathlib import Path

from agent_capture.driver import MockDriver, SubprocessDriver
from agent_capture.otel import to_otel_spans
from agent_capture.replay import efficiency_score, replay
from agent_capture.trace import SpanKind, Trace

EXAMPLE = Path(__file__).resolve().parent.parent / "data" / "example-trace.json"


def test_mock_driver_trace():
    t = MockDriver().run("hi")
    assert t.turn_count() == 2 and len(t.tool_calls()) == 1 and t.total_tokens() == 100


def test_subprocess_driver_drives_a_real_process():
    # Use python itself as a trivial 'agent' that echoes the task.
    drv = SubprocessDriver([sys.executable, "-c", "import sys; print('ANSWER:', sys.argv[1])"])
    t = drv.run("42")
    assert t.success is True
    assert "ANSWER: 42" in t.final_output
    agent_span = t.by_kind(SpanKind.agent)[0]
    assert agent_span.attributes["exit_code"] == 0
    assert agent_span.attributes["wall_ms"] >= 0


def test_subprocess_driver_captures_failure_as_data():
    drv = SubprocessDriver([sys.executable, "-c", "import sys; sys.exit(3)"])
    t = drv.run("x")
    assert t.success is False
    assert t.by_kind(SpanKind.agent)[0].attributes["exit_code"] == 3


def test_replay_no_agent():
    trace = Trace.load(EXAMPLE)
    assert replay(trace, lambda tr: tr.turn_count()) == 2
    assert 0.0 < efficiency_score(trace) <= 1.0


def test_otel_export_shapes_gen_ai_spans():
    spans = to_otel_spans(Trace.load(EXAMPLE))
    assert len(spans) == 3
    llm = next(s for s in spans if s["attributes"]["gen_ai.operation.name"] == "llm")
    assert llm["attributes"]["gen_ai.request.model"] == "mock-1"
    assert llm["attributes"]["gen_ai.usage.output_tokens"] == 40
    tool = next(s for s in spans if s["attributes"]["gen_ai.operation.name"] == "tool")
    assert tool["attributes"]["gen_ai.tool.name"] == "search"
