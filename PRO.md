# Planner Record

## Frozen MVP Scope

Build a local Codex Plugin MVP that accepts one ticker from the current Nasdaq-listed U.S. equity universe, retrieves yfinance data, calculates deterministic technical indicators, captures core financial, analyst-summary, and news fields, and writes a Wall Street analyst-style Markdown memo plus structured JSON.

No live ranking, portfolio construction, personalization, or invented valuation model is in scope. Recommendation and target-price language may appear when it is sourced from yfinance summary fields or news headlines. The tool must label those values as source-provided context and must not invent a target price when yfinance does not provide one. The ticker universe is loaded from Nasdaq Trader's listed-symbol directory instead of a frozen Top 50 list.

## Roles

- planner: freezes scope, file structure, tests, and evaluation criteria.
- executor: implements only the planner-approved MVP and records progress in `run_log.md`.
- ledger/evaluator: records reproducibility-focused evaluation in `session_log.md`, `evaluation.md`, and `judge_score.md`.

## File Structure

- `src/`: Python package and CLI entrypoint.
- `tests/`: deterministic pytest suite.
- `scripts/verify.sh`: dependency, lint, type-check, tests, smoke test, output validation.
- `outputs/`: generated report and JSON artifacts.
- Planner docs: `PRO.md`, `CLAUDE.md`, `checklist.md`, `acceptance_criteria.md`.
- Execution/evaluation docs: `run_log.md`, `session_log.md`, `evaluation.md`, `judge_score.md`, `done.md`.

## Deterministic Test Scenarios

1. Supported ticker AAPL executes successfully.
2. Lowercase input aapl normalizes to AAPL.
3. Non-Nasdaq or malformed ticker fails clearly.
4. Missing market data fails safely.
5. Technical indicators produce numeric outputs.
6. RSI remains within 0-100.
7. News count limited to 3-5.
8. Report still generates without news.
9. Markdown output file exists.
10. JSON output file exists.
11. Generated memo includes analyst-style sections for investment thesis, key debate, valuation context, technical setup, catalysts, risks, data quality, and follow-up diligence.
12. Nasdaq universe loader parses current Nasdaq-listed symbols and includes non-Top-50 Nasdaq tickers.
13. `--list` prints the current Nasdaq-listed universe.

## Judge Evaluation Criteria

- 20 points: Nasdaq-listed ticker validation and CLI behavior.
- 20 points: yfinance data collection with safe missing-data handling.
- 20 points: technical indicators and financial/news summaries.
- 15 points: Markdown and JSON output quality.
- 15 points: tests, lint, type-check, and verification script.
- 10 points: source attribution, analyst-summary field handling, signal quality, news materiality, and documentation.

