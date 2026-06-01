# Acceptance Criteria

Accepted when all of the following are true:

- `python -m src.main AAPL` creates `outputs/AAPL_report.md` and `outputs/AAPL_data.json`.
- Non-Nasdaq or malformed tickers fail with a clear error.
- Lowercase supported tickers normalize to uppercase.
- Missing market data and network failures fail safely.
- Technical indicators include 20-day moving average, 50-day moving average, RSI, recent returns, and volatility.
- Financial summary includes market cap, trailing PE, forward PE, revenue growth, profit margin, and debt/equity when available.
- Analyst summary includes yfinance-provided target mean price, recommendation key, recommendation mean, and analyst opinion count when available.
- Recent news is limited to 3-5 items when available.
- Report can still generate without news.
- Memo includes the mandatory disclaimer.
- Memo includes analyst-style investment thesis, key debate, valuation context, technical setup, catalysts, risk matrix, data quality, and follow-up diligence sections.
- JSON includes structured signals, news materiality classifications, and data quality metrics.
- Recommendation and target-price language is allowed only when source-provided by yfinance summary fields or recent news; the tool does not invent a target price.
- Ticker validation uses the current Nasdaq-listed universe from Nasdaq Trader's symbol directory rather than the old fixed Top 50 whitelist.
- `python -m ruff check src tests` passes.
- `python -m mypy src` passes.
- `python -m pytest -q` reports 12 passing tests.
- `scripts/verify.sh` completes successfully.

