# Acceptance Criteria

Accepted when all of the following are true:

- `python -m src.main AAPL` creates `outputs/AAPL_report.md` and `outputs/AAPL_data.json`.
- Unsupported tickers fail with a clear error.
- Lowercase supported tickers normalize to uppercase.
- Missing market data and network failures fail safely.
- Technical indicators include 20-day moving average, 50-day moving average, RSI, recent returns, and volatility.
- Financial summary includes market cap, trailing PE, forward PE, revenue growth, profit margin, and debt/equity when available.
- Recent news is limited to 3-5 items when available.
- Report can still generate without news.
- Memo includes the mandatory disclaimer.
- Generated memo contains no forbidden recommendation language outside the mandatory disclaimer.
- `python -m ruff check src tests` passes.
- `python -m mypy src` passes.
- `python -m pytest -q` reports 12 passing tests.
- `scripts/verify.sh` completes successfully.

