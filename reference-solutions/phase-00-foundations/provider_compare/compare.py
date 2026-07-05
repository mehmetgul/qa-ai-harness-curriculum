"""Run one prompt across many providers and summarise the outcome.

This is the tiny 'harness' core: a driver loop that never crashes on a single
provider's failure — it captures the error as data instead. That capture-don't-crash
habit is the whole game in later phases.
"""
from __future__ import annotations

from typing import List

from .models import ProviderResult
from .providers import Provider


def run_comparison(providers: List[Provider], prompt: str) -> List[ProviderResult]:
    results: List[ProviderResult] = []
    for p in providers:
        try:
            results.append(p.complete(prompt))
        except NotImplementedError as exc:
            results.append(ProviderResult(provider=p.name, model=p.model, error=str(exc)))
        except Exception as exc:  # network / auth / rate-limit — record, don't die
            results.append(
                ProviderResult(provider=p.name, model=p.model, error=f"{type(exc).__name__}: {exc}")
            )
    return results


def fastest(results: List[ProviderResult]):
    ok = [r for r in results if r.ok]
    return min(ok, key=lambda r: r.latency_ms) if ok else None


def cheapest(results: List[ProviderResult]):
    ok = [r for r in results if r.ok]
    return min(ok, key=lambda r: r.cost_usd) if ok else None
