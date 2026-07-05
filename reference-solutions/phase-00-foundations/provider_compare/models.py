"""Typed result of one provider call — the row your comparison table renders."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class ProviderResult(BaseModel):
    """One provider's answer to one prompt, with the metrics a tester cares about."""

    provider: str
    model: str
    text: str = ""
    latency_ms: float = 0.0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0
    error: Optional[str] = None

    @property
    def ok(self) -> bool:
        return self.error is None
