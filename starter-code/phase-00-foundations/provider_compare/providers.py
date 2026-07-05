"""Providers: a base class, a keyless FakeProvider, and TODO stubs for the real APIs.

Your Phase 0 / Module 3 lab is to implement the three real providers. The FakeProvider
is already done so the whole harness runs (and its tests pass) before you write a line.
"""
from __future__ import annotations

import time

from .models import ProviderResult


class Provider:
    name = "base"

    def __init__(self, model: str):
        self.model = model

    def complete(self, prompt: str) -> ProviderResult:  # pragma: no cover - interface
        raise NotImplementedError


class FakeProvider(Provider):
    """Deterministic, offline provider so the harness runs with zero API keys."""

    name = "fake"

    def complete(self, prompt: str) -> ProviderResult:
        t0 = time.perf_counter()
        text = f"[fake:{self.model}] " + " ".join(reversed(prompt.split()))[:120]
        return ProviderResult(
            provider=self.name,
            model=self.model,
            text=text,
            latency_ms=(time.perf_counter() - t0) * 1000,
            prompt_tokens=max(1, len(prompt) // 4),
            completion_tokens=max(1, len(text) // 4),
            cost_usd=0.0,
        )


class OpenAIProvider(Provider):
    name = "openai"

    def complete(self, prompt: str) -> ProviderResult:
        # TODO(LAB 3): call OpenAI and return a ProviderResult.
        #   1. lazy-import inside this method:  from openai import OpenAI
        #   2. client.chat.completions.create(model=self.model, messages=[...], max_tokens=256)
        #   3. measure latency with time.perf_counter()
        #   4. read usage.prompt_tokens / usage.completion_tokens
        #   5. compute cost (see reference-solutions for the pricing pattern)
        raise NotImplementedError("implement OpenAIProvider.complete (Phase 0, Module 3)")


class AnthropicProvider(Provider):
    name = "anthropic"

    def complete(self, prompt: str) -> ProviderResult:
        # TODO(LAB 3): call the Anthropic messages API and return a ProviderResult.
        raise NotImplementedError("implement AnthropicProvider.complete (Phase 0, Module 3)")


class GeminiProvider(Provider):
    name = "gemini"

    def complete(self, prompt: str) -> ProviderResult:
        # TODO(LAB 3): call Gemini and return a ProviderResult.
        raise NotImplementedError("implement GeminiProvider.complete (Phase 0, Module 3)")


# Registry the CLI reads when you pass --providers openai anthropic gemini
REAL_PROVIDERS = {
    "openai": (OpenAIProvider, "gpt-4o-mini"),
    "anthropic": (AnthropicProvider, "claude-haiku-4-5"),
    "gemini": (GeminiProvider, "gemini-2.5-flash"),
}
