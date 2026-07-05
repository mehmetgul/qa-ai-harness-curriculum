"""Providers — reference solution. The three real APIs are implemented with lazy
imports (so tests and the offline mode need none of the SDKs installed) plus token
accounting and cost. FakeProvider keeps the harness runnable with zero keys.
"""
from __future__ import annotations

import time

from .models import ProviderResult

# USD per 1,000,000 tokens (input, output). Pricing changes — VERIFY against the
# provider docs before you trust the $ column. Update the model ids too.
PRICING = {
    "gpt-4o-mini": (0.15, 0.60),
    "claude-haiku-4-5": (1.00, 5.00),
    "gemini-2.5-flash": (0.30, 2.50),
}


def cost_usd(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    inp, out = PRICING.get(model, (0.0, 0.0))
    return prompt_tokens / 1_000_000 * inp + completion_tokens / 1_000_000 * out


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
        from openai import OpenAI  # lazy so tests/offline need no SDK

        client = OpenAI()
        t0 = time.perf_counter()
        resp = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=256,
        )
        latency_ms = (time.perf_counter() - t0) * 1000
        u = resp.usage
        pt, ct = u.prompt_tokens, u.completion_tokens
        return ProviderResult(
            provider=self.name,
            model=self.model,
            text=(resp.choices[0].message.content or "").strip(),
            latency_ms=latency_ms,
            prompt_tokens=pt,
            completion_tokens=ct,
            cost_usd=cost_usd(self.model, pt, ct),
        )


class AnthropicProvider(Provider):
    name = "anthropic"

    def complete(self, prompt: str) -> ProviderResult:
        from anthropic import Anthropic

        client = Anthropic()
        t0 = time.perf_counter()
        resp = client.messages.create(
            model=self.model,
            max_tokens=256,
            messages=[{"role": "user", "content": prompt}],
        )
        latency_ms = (time.perf_counter() - t0) * 1000
        pt, ct = resp.usage.input_tokens, resp.usage.output_tokens
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        return ProviderResult(
            provider=self.name,
            model=self.model,
            text=text.strip(),
            latency_ms=latency_ms,
            prompt_tokens=pt,
            completion_tokens=ct,
            cost_usd=cost_usd(self.model, pt, ct),
        )


class GeminiProvider(Provider):
    name = "gemini"

    def complete(self, prompt: str) -> ProviderResult:
        from google import genai

        client = genai.Client()
        t0 = time.perf_counter()
        resp = client.models.generate_content(model=self.model, contents=prompt)
        latency_ms = (time.perf_counter() - t0) * 1000
        um = getattr(resp, "usage_metadata", None)
        pt = getattr(um, "prompt_token_count", 0) or 0
        ct = getattr(um, "candidates_token_count", 0) or 0
        return ProviderResult(
            provider=self.name,
            model=self.model,
            text=(resp.text or "").strip(),
            latency_ms=latency_ms,
            prompt_tokens=pt,
            completion_tokens=ct,
            cost_usd=cost_usd(self.model, pt, ct),
        )


REAL_PROVIDERS = {
    "openai": (OpenAIProvider, "gpt-4o-mini"),
    "anthropic": (AnthropicProvider, "claude-haiku-4-5"),
    "gemini": (GeminiProvider, "gemini-2.5-flash"),
}
