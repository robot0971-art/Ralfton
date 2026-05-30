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
python -m src.main AAPL

python - <<'PY'
from pathlib import Path
from src.constants import MANDATORY_DISCLAIMER
from src.validation import find_forbidden_terms

report = Path("outputs/AAPL_report.md")
data = Path("outputs/AAPL_data.json")
if not report.exists():
    raise SystemExit("missing outputs/AAPL_report.md")
if not data.exists():
    raise SystemExit("missing outputs/AAPL_data.json")

text = report.read_text(encoding="utf-8")
scan_text = text.replace(MANDATORY_DISCLAIMER, "")
found = find_forbidden_terms(scan_text)
if found:
    raise SystemExit(f"forbidden language found: {found}")
PY

echo "verification passed"
