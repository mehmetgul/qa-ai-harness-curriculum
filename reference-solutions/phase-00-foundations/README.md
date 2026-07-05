# Phase 0 reference — Provider Comparison CLI (finished)

A complete, working version of the Phase 0 capstone. **Try the starter first** — this is
here so you can compare your approach and unblock yourself, not copy-paste.

What's implemented over the starter: the three real providers (`OpenAIProvider`,
`AnthropicProvider`, `GeminiProvider`) with lazy SDK imports, token accounting, and a
`cost_usd()` pricing helper.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install pydantic rich python-dotenv pytest
pytest                                                 # green with no keys / no SDKs

# Offline demo (fake providers):
python -m provider_compare "Explain a token in one sentence." --mock

# Real run:
pip install openai anthropic google-genai
cp .env.example .env      # add your keys
python -m provider_compare "Explain a token in one sentence." --providers openai anthropic gemini
```

## How it stays testable without keys
- Real SDKs (`openai`, `anthropic`, `google-genai`) are **lazy-imported** inside each
  provider's `complete()`, so tests and `--mock` need none of them.
- The run loop **captures** any error (missing SDK, missing key, rate-limit) as a
  `ProviderResult.error` instead of crashing — the same capture-don't-crash pattern the
  full Phase 5 harness relies on.

> ⚠️ Prices in `PRICING` are illustrative — verify against provider docs before trusting
> the `$` column, and update the model ids to the current ones.
