"""Portable capture: map a Trace to OpenTelemetry GenAI spans.

Parsing a vendor's private log format is brittle — when they change it, your capture breaks.
OpenTelemetry `gen_ai.*` semantic conventions are the portable fallback every serious
harness emits. Your lab: implement the mapping (as plain dicts — no OTel SDK required).
"""
from __future__ import annotations

from typing import Any, Dict, List

from .trace import Trace


def to_otel_spans(trace: Trace) -> List[Dict[str, Any]]:
    # TODO(LAB): return one dict per Span shaped like an OTel span, e.g.
    #   {
    #     "name": span.name,
    #     "start_time_ms": span.start_ms,
    #     "end_time_ms": span.end_ms,
    #     "attributes": {
    #         "gen_ai.operation.name": span.kind.value,
    #         "gen_ai.request.model": span.attributes.get("model"),
    #         "gen_ai.usage.output_tokens": span.attributes.get("tokens"),
    #         ... (only include keys that are present)
    #     },
    #   }
    # Include a top-level attribute for the trace id so spans can be correlated.
    raise NotImplementedError("implement to_otel_spans (Phase 4 — OTel capture)")
