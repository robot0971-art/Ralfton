# Executor Instructions

Implement only the MVP described in `PRO.md`.

Rules:

- Use `python -m src.main TICKER` as the primary CLI.
- Keep the ticker universe fixed in `src/constants.py`.
- Use yfinance only for price history, summary fields, and recent news.
- Treat missing unavailable values as `Data unavailable`.
- Never generate investment advice or recommendation language.
- Persist important implementation decisions to `run_log.md`.
- Validate with `scripts/verify.sh` before marking complete.

