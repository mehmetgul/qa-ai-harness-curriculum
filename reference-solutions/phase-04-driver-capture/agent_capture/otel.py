"""Portable capture — reference solution. Maps a Trace to OTel GenAI spans as plain dicts
(no OTel SDK required), following the `gen_ai.*` semantic conventions.
"""
from __future__ import annotations

from typing import Any, Dict, List

from .trace import Trace


def to_otel_spans(trace: Trace) -> List[Dict[str, Any]]:
    spans: List[Dict[str, Any]] = []
    for s in trace.spans:
        attrs: Dict[str, Any] = {
            "gen_ai.operation.name": s.kind.value,
            "gen_ai.trace_id": trace.trace_id,
        }
        model = s.attributes.get("model")
        if model is not None:
            attrs["gen_ai.request.model"] = model
        tokens = s.attributes.get("tokens")
        if tokens is not None:
            attrs["gen_ai.usage.output_tokens"] = int(tokens)
        if s.kind.value == "tool":
            attrs["gen_ai.tool.name"] = s.name
        spans.append(
            {
                "name": s.name,
                "start_time_ms": s.start_ms,
                "end_time_ms": s.end_ms,
                "attributes": attrs,
            }
        )
    return spans
