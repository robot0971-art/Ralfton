# Planner Record

## Frozen MVP Scope

Build a local Codex Plugin MVP that accepts one ticker from a fixed Nasdaq Top 50 U.S. stock whitelist, retrieves yfinance data, calculates deterministic technical indicators, captures core financial and news summaries, and writes an informational Markdown memo plus structured JSON.

No live ranking, portfolio construction, valuation model, target price, personalization, or recommendation workflow is in scope.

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
3. Unsupported ticker fails clearly.
4. Missing market data fails safely.
5. Technical indicators produce numeric outputs.
6. RSI remains within 0-100.
7. News count limited to 3-5.
8. Report still generates without news.
9. Markdown output file exists.
10. JSON output file exists.
11. Generated memo contains no forbidden recommendation language.
12. Fixed whitelist contains exactly the approved 50 tickers.

## Judge Evaluation Criteria

- 20 points: fixed-scope ticker validation and CLI behavior.
- 20 points: yfinance data collection with safe missing-data handling.
- 20 points: technical indicators and financial/news summaries.
- 15 points: Markdown and JSON output quality.
- 15 points: tests, lint, type-check, and verification script.
- 10 points: recommendation-language guardrails and documentation.

