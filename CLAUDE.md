# Executor Instructions

Implement only the MVP described in `PRO.md`.

Rules:

- Use `python -m src.main TICKER` as the primary CLI.
- Validate tickers against the current Nasdaq-listed universe loaded from Nasdaq Trader's listed-symbol directory.
- Use yfinance only for price history, summary fields, and recent news.
- Treat missing unavailable values as `Data unavailable`.
- Allow recommendation, rating, and target-price language only when it is sourced from yfinance summary fields or recent news.
- Never invent target prices, analyst ratings, or personalized suitability advice.
- Persist important implementation decisions to `run_log.md`.
- Validate with `scripts/verify.sh` before marking complete.

