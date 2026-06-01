# Run Log

## 2026-05-30

- Created `src/` package with constants, validation, indicators, yfinance collection, memo rendering, and CLI entrypoint.
- Added fixed whitelist of 50 supported tickers exactly as requested.
- Added deterministic unavailable-data handling with `데이터 없음`.
- Added forbidden-language detection and redaction for dynamic memo text, including yfinance news headlines.
- Added `tests/test_mvp.py` covering the 12 deterministic scenarios.
- Added `scripts/verify.sh` for dependency validation, lint, type-check, tests, CLI smoke test, forbidden-language scan, and artifact validation.
- Installed/validated required dependencies from `requirements.txt`.
- Fixed lint and mypy issues.
- Ran `C:\Program Files\Git\bin\bash.exe scripts/verify.sh` successfully.

## 2026-06-01 Nasdaq Universe Expansion

- Replaced the fixed Nasdaq Top 50 whitelist with a current Nasdaq-listed symbol loader backed by Nasdaq Trader's `nasdaqlisted.txt` directory.
- Added `src/universe.py` to parse Nasdaq-listed symbols, exclude test issues, exclude ETFs, and fail clearly when the universe cannot be loaded.
- Updated ticker validation so malformed symbols fail before lookup and non-Nasdaq symbols fail against the current loaded universe.
- Updated `--list` to print the current Nasdaq-listed universe instead of the old frozen Top 50 list.
- Updated planner, acceptance, README, AGENTS, CLAUDE, and skill documentation from Top 50 scope to Nasdaq-listed universe scope.
- Replaced the fixed-50 test with parser and `--list` tests; test coverage now has 15 deterministic scenarios.
- Updated `scripts/verify.sh` to confirm the loaded Nasdaq universe includes AAPL and non-Top-50 smoke ticker INTC while excluding ZZZZ.
- Ran `python -m src.main INTC --output-dir outputs` successfully, producing `outputs/INTC_report.md` and `outputs/INTC_data.json`.

## 2026-06-01 Report Quality Upgrade

- Added conditional signal interpretation for momentum, valuation, target-price context, and fundamentals.
- Added source target gap calculation versus latest close.
- Added news materiality classification across earnings/guidance, product/technology, regulatory/legal, macro/rates, competitive, capital allocation, and low-relevance categories.
- Added data quality scoring with missing-field counts and coverage labels.
- Expanded Markdown output with Signal Dashboard, Investment Thesis, Key Debate, News Materiality, Catalysts, Risk Matrix, and Data Quality sections.
- Preserved structured `signals`, `news_analysis`, and `data_quality` in JSON output.
- Updated deterministic tests to 16 scenarios and expanded `scripts/verify.sh` required-section checks.
- Ran `C:\Program Files\Git\bin\bash.exe scripts/verify.sh` successfully.

## 2026-06-01

- Updated `PRO.md` scope from recommendation-language blocking to Wall Street analyst-style research support.
- Added yfinance analyst-summary fields: mean/high/low target price, recommendation key, recommendation mean, and analyst opinion count.
- Added deterministic analyst sections for thesis context, valuation context, technical setup, upside factors, downside factors, and follow-up diligence.
- Removed generated memo recommendation-language redaction so yfinance-sourced ratings, target-price fields, and news headlines remain visible.
- Kept guardrails against invented target prices, invented ratings, and personalized suitability advice.
- Standardized unavailable values as `Data unavailable`.
- Switched generated report headings to ASCII English to avoid mojibake in Markdown outputs.
- Updated tests to 13 deterministic scenarios and revised `scripts/verify.sh` to validate analyst-style sections.
- Installed missing verification dependencies from `requirements.txt`.
- Ran `C:\Program Files\Git\bin\bash.exe scripts/verify.sh` successfully.
## 2026-06-01 - NVDA Korean memo output

- User requested the NVDA report in Korean after the default CLI report was generated in English.
- Kept the primary CLI behavior unchanged (`python -m src.main NVDA`) and added a Korean-language derivative report at `outputs/NVDA_report_ko.md` based only on the generated yfinance-backed NVDA data.
- Preserved source-provided recommendation and target-price language as yfinance context, without inventing ratings, target prices, or personalized advice.
