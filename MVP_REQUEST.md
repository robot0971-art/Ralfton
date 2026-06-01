# Nasdaq Research Memo Codex Plugin MVP

## User Request

Build a local Codex Plugin MVP that accepts one Nasdaq-listed ticker, uses yfinance for price history, summary fields, and recent news, and generates a Wall Street analyst-style Markdown research memo plus structured JSON.

The ticker universe should cover the current Nasdaq-listed symbol directory rather than the old fixed Top 50 whitelist.

## MVP Goal

The project is a local Codex Desktop plugin skill. The user enters one ticker through:

```powershell
python -m src.main TICKER
```

The plugin validates that ticker against Nasdaq Trader's listed-symbol directory, collects yfinance-backed data, and writes Markdown and JSON artifacts.

## Core Features

- Single ticker CLI input.
- Current Nasdaq-listed symbol validation.
- yfinance-backed price history collection.
- Technical indicator calculation:
  - 20-day moving average
  - 50-day moving average
  - RSI
  - Recent returns
  - Volatility
- Core financial summary collection:
  - market cap
  - trailing PE
  - forward PE
  - revenue growth
  - profit margin
  - debt/equity
- Analyst summary collection when available:
  - target mean price
  - target high price
  - target low price
  - recommendation key
  - recommendation mean
  - analyst opinion count
- Recent news collection, limited to 3-5 items when available.
- Conditional signal interpretation for momentum, valuation, target-price context, and fundamentals.
- News materiality classification.
- Data quality scoring and missing-field reporting.
- Catalyst, key debate, risk matrix, and follow-up diligence sections.
- Analyst-style Markdown memo generation.
- Structured JSON output generation.

## Constraints

- Do not implement live ranking, portfolio construction, personalization, or an invented valuation model.
- Recommendation, rating, and target-price language may appear when it is sourced from yfinance summary fields or recent news.
- Do not invent target prices, analyst ratings, or personalized suitability advice.
- Missing or unavailable data is shown as `Data unavailable`.

## Example

```powershell
python -m src.main AAPL
```

Generated artifacts:

```text
outputs/AAPL_report.md
outputs/AAPL_data.json
```

## Verification

```powershell
& 'C:\Program Files\Git\bin\bash.exe' scripts/verify.sh
```

The verification script checks dependencies, lint, type-checking, deterministic tests, Nasdaq universe loading, CLI smoke execution, and output validation.
