# Phase 0 starter — Provider Comparison CLI

The skeleton for the Phase 0 capstone. The **harness plumbing is done** (result schema,
run loop, table, an offline `FakeProvider`); your job in **Module 3** is to implement the
three real providers where you see `TODO(LAB 3)`.

> Copy this folder into **your own** repo — don't edit in place — so you can always diff
> against the clean scaffold.

## Run it (works immediately, no API keys)

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install pydantic rich python-dotenv pytest
pytest                        # 3 tests pass on a clean clone
python -m provider_compare "Explain a token in one sentence."   # runs offline fakes
```

## Your lab

1. Implement `OpenAIProvider`, `AnthropicProvider`, `GeminiProvider` in `provider_compare/providers.py`.
2. `pip install openai anthropic google-genai`, copy `.env.example` → `.env`, add your keys.
3. Run the real thing:

```bash
python -m provider_compare "Explain a token in one sentence." --providers openai anthropic gemini
```

Keep the existing tests green as you go. A finished version lives in
`reference-solutions/phase-00-foundations/` — **try first, peek after.**

## Files

```
provider_compare/
├── models.py      # ProviderResult — the metrics each call records
├── providers.py   # Provider base + FakeProvider (done) + 3 TODO stubs  ← your lab
├── compare.py     # run_comparison() — capture-don't-crash driver loop (done)
├── cli.py         # argparse + rich table (done)
└── __main__.py
tests/test_compare.py
```
