# Nasdaq Research Memo

Codex Plugin MVP for one-ticker, informational Nasdaq research memos.

The plugin validates tickers against the current Nasdaq-listed symbol directory, fetches data with `yfinance`, computes a technical snapshot, collects key financial and analyst-summary fields, classifies recent news materiality, scores data quality, and writes analyst-style Markdown/JSON artifacts.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.main AAPL
```

Outputs:

- `outputs/AAPL_report.md`
- `outputs/AAPL_data.json`

## Verify

```powershell
& 'C:\Program Files\Git\bin\bash.exe' scripts/verify.sh
```

On Unix-like shells:

```bash
bash scripts/verify.sh
```

## Scope

The ticker universe is loaded from Nasdaq Trader's listed-symbol directory. This is a current Nasdaq-listed universe, not a ranking service.

## Guardrails

- The memo is public-data research assistance only.
- The memo includes a mandatory disclaimer.
- Recommendation, rating, and target-price language is displayed when it is sourced from yfinance summary fields or recent news.
- The tool does not invent target prices, analyst ratings, or personalized suitability advice.
- `yfinance` price, financial, and news availability can vary by ticker and network conditions.
