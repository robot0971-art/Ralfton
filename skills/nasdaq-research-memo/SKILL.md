---
name: nasdaq-research-memo
description: Create a concise decision-support investment research memo for one supported Nasdaq large-cap ticker using yfinance price data, technical indicators, financial summary fields, and recent news. Use when the user asks for a Nasdaq stock research memo, ticker analysis, supported ticker list, or yfinance-backed equity snapshot. Do not make buy, sell, or hold recommendations.
---

# Nasdaq Research Memo

Use this skill when the user asks Codex to research one stock in the fixed Nasdaq top-50 universe.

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
4. Write a concise decision-support memo in Korean or the user's requested language.

## Memo Rules

- Stay within the fixed supported ticker universe.
- Include price context, technical indicators, key financial summary, and 3-5 recent news items when available.
- Do not provide buy, sell, hold, target-price, or suitability recommendations.
- Frame conclusions as decision-support observations, uncertainties, and follow-up diligence questions.
- Mention when yfinance data is missing, delayed, or incomplete.

## Supported Universe

The source of truth is `src/constants.py`. Use `--list` to show the current fixed list.
