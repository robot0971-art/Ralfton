"""Ticker validation."""

from __future__ import annotations

import re

from src.universe import load_nasdaq_tickers

TICKER_PATTERN = re.compile(r"^[A-Z][A-Z0-9.-]{0,9}$")


def normalize_ticker(ticker: str) -> str:
    normalized = ticker.strip().upper()
    if not TICKER_PATTERN.fullmatch(normalized):
        raise ValueError(f"Malformed ticker '{ticker}'. Use a Nasdaq-listed ticker symbol.")
    if normalized not in load_nasdaq_tickers():
        raise ValueError(f"Unsupported ticker '{ticker}'. Use a current Nasdaq-listed ticker symbol.")
    return normalized
