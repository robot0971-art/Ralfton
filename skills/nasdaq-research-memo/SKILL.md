---
name: nasdaq-research-memo
description: Create a Wall Street analyst-style research memo for one Nasdaq-listed ticker using yfinance price history, technical indicators, financial summary fields, analyst summary fields, signal interpretation, news materiality classification, and recent news. Use when the user asks for a Nasdaq stock research memo, ticker analysis, target-price context, analyst-rating context, supported ticker list, or yfinance-backed equity snapshot.
---

# Nasdaq Research Memo

Use this skill when the user asks Codex to research one stock in the Nasdaq-listed equity universe.

## Workflow

1. Confirm the input is a single ticker symbol.
2. Run the local collector:

```powershell
python -m src.main <TICKER>
```

Useful options:

```powershell
python -m src.main --list
python -m src.main <TICKER> --output-dir outputs
```

3. Use the script output as the evidence base for the memo.
4. Write an analyst-style memo in Korean or the user's requested language.

## Memo Rules

- Stay within the Nasdaq-listed symbol universe returned by the local CLI.
- Include price context, technical indicators, key financial summary, signal dashboard, news materiality, data quality, and 3-5 recent news items when available.
- Recommendation, rating, and target-price language may be included only when it is directly sourced from yfinance summary fields or recent news.
- Do not invent a target price, rating, estimate, or valuation model output when yfinance does not provide it.
- Frame conclusions around investment thesis, key debate, valuation context, technical setup, catalysts, upside/downside factors, risk matrix, data quality, and follow-up diligence questions.
- Mention when yfinance data is missing, delayed, or incomplete.

## Supported Universe

The source of truth is Nasdaq Trader's listed-symbol directory, loaded through the local CLI. Use `--list` to show the current symbols.
