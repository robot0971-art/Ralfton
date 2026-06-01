"""Nasdaq-listed ticker universe loading."""

from __future__ import annotations

from urllib.error import URLError
from urllib.request import urlopen

from src.constants import NASDAQ_LISTED_URL


class NasdaqUniverseError(RuntimeError):
    """Raised when the Nasdaq-listed universe cannot be loaded."""


def parse_nasdaq_listed(raw_text: str) -> frozenset[str]:
    tickers: set[str] = set()
    for line in raw_text.splitlines():
        if not line or line.startswith("Symbol|") or line.startswith("File Creation Time:"):
            continue
        columns = line.split("|")
        if len(columns) < 7:
            continue
        symbol = columns[0].strip().upper()
        test_issue = columns[3].strip().upper()
        financial_status = columns[4].strip().upper()
        etf = columns[6].strip().upper()
        if not symbol or test_issue == "Y" or financial_status == "D" or etf == "Y":
            continue
        tickers.add(symbol)
    return frozenset(tickers)


def load_nasdaq_tickers(url: str = NASDAQ_LISTED_URL, timeout: float = 15) -> frozenset[str]:
    try:
        with urlopen(url, timeout=timeout) as response:
            raw_text = response.read().decode("utf-8", errors="replace")
    except (OSError, URLError) as exc:
        raise NasdaqUniverseError(f"Unable to load Nasdaq ticker universe: {exc}") from exc

    tickers = parse_nasdaq_listed(raw_text)
    if not tickers:
        raise NasdaqUniverseError("Nasdaq ticker universe was empty after parsing.")
    return tickers
