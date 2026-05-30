# Nasdaq Research Memo

Codex Plugin MVP for one-ticker, informational Nasdaq research memos.

The plugin uses a fixed Nasdaq Top 50 whitelist, fetches data with `yfinance`, computes a technical snapshot, collects key financial summary fields, includes 3-5 recent news items when available, and writes Markdown/JSON artifacts.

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

The ticker universe is fixed in code and is an MVP input universe rather than a live ranking service.

## Guardrails

- The memo is informational research assistance only.
- The memo includes a mandatory disclaimer.
- Dynamic memo text is scanned and redacted for prohibited recommendation language.
- `yfinance` price, financial, and news availability can vary by ticker and network conditions.
