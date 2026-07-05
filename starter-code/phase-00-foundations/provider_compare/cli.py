"""`python -m provider_compare "your prompt"` — compares providers in a table.

Runs on offline fake providers by default, so it works before you've written any
real provider or set any API key. Pass --providers to call the real ones.
"""
from __future__ import annotations

import argparse
from typing import List, Optional

from .compare import cheapest, fastest, run_comparison
from .providers import REAL_PROVIDERS, FakeProvider, Provider


def build_providers(names: Optional[List[str]], mock: bool) -> List[Provider]:
    if mock or not names:
        return [FakeProvider("mock-a"), FakeProvider("mock-b")]
    providers: List[Provider] = []
    for n in names:
        cls, model = REAL_PROVIDERS[n]
        providers.append(cls(model))
    return providers


def render(results) -> None:
    from rich.console import Console
    from rich.table import Table

    console = Console()
    table = Table(title="Provider comparison", show_lines=True)
    for col in ("Provider", "Model", "Latency (ms)", "Tokens in/out", "Cost ($)", "Response / error"):
        table.add_column(col, overflow="fold")
    for r in results:
        table.add_row(
            r.provider,
            r.model,
            f"{r.latency_ms:.0f}",
            f"{r.prompt_tokens}/{r.completion_tokens}",
            f"{r.cost_usd:.6f}",
            r.text if r.ok else f"[red]{r.error}[/red]",
        )
    console.print(table)
    f, c = fastest(results), cheapest(results)
    if f:
        console.print(f"Fastest:  [green]{f.provider}[/green]  ({f.latency_ms:.0f} ms)")
    if c:
        console.print(f"Cheapest: [green]{c.provider}[/green]  (${c.cost_usd:.6f})")


def main(argv: Optional[List[str]] = None) -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass

    ap = argparse.ArgumentParser(description="Compare LLM providers on one prompt.")
    ap.add_argument("prompt", nargs="?", default="Say 'ok' and nothing else.")
    ap.add_argument("--providers", nargs="*", choices=list(REAL_PROVIDERS), help="real providers to call")
    ap.add_argument("--mock", action="store_true", help="use offline fake providers (no keys)")
    args = ap.parse_args(argv)

    results = run_comparison(build_providers(args.providers, args.mock), args.prompt)
    render(results)


if __name__ == "__main__":
    main()
