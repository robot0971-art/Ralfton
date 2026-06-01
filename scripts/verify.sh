#!/usr/bin/env bash
set -euo pipefail

python - <<'PY'
import importlib.util
for package in ("yfinance", "pandas", "numpy", "pytest", "ruff", "mypy"):
    if importlib.util.find_spec(package) is None:
        raise SystemExit(f"missing dependency: {package}")
PY

python -m ruff check src tests
python -m mypy src
python -m pytest -q

python - <<'PY'
from src.universe import load_nasdaq_tickers

symbols = load_nasdaq_tickers()
if "AAPL" not in symbols:
    raise SystemExit("Nasdaq universe missing AAPL")
if "INTC" not in symbols:
    raise SystemExit("Nasdaq universe missing non-Top-50 smoke ticker INTC")
if "ZZZZ" in symbols:
    raise SystemExit("Nasdaq universe unexpectedly contains ZZZZ")
PY

python -m src.main AAPL

python - <<'PY'
from pathlib import Path

report = Path("outputs/AAPL_report.md")
data = Path("outputs/AAPL_data.json")
if not report.exists():
    raise SystemExit("missing outputs/AAPL_report.md")
if not data.exists():
    raise SystemExit("missing outputs/AAPL_data.json")

text = report.read_text(encoding="utf-8")
required_sections = (
    "## Analyst Snapshot",
    "## Signal Dashboard",
    "## Investment Thesis",
    "## Thesis Context",
    "## Key Debate",
    "## Valuation Context",
    "## Technical Setup",
    "## News Materiality",
    "## Catalysts",
    "## Upside Factors",
    "## Downside Factors",
    "## Risk Matrix",
    "## Data Quality",
)
missing = [section for section in required_sections if section not in text]
if missing:
    raise SystemExit(f"missing analyst sections: {missing}")
PY

echo "verification passed"
