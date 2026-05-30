"""Deterministic technical indicator calculations."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd


def clean_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, (np.floating, float)):
        number = float(value)
        if math.isnan(number) or math.isinf(number):
            return None
        return round(number, 4)
    if isinstance(value, pd.Timestamp):
        return value.date().isoformat()
    return value


def pct_change(new: float | None, old: float | None) -> float | None:
    if new is None or old is None or old == 0:
        return None
    old_value = float(old)
    result = clean_value(((float(new) - old_value) / old_value) * 100)
    return float(result) if result is not None else None


def compute_rsi(close: pd.Series, window: int = 14) -> float | None:
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(window).mean()
    loss = (-delta.clip(upper=0)).rolling(window).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    valid = rsi.dropna()
    if not valid.empty:
        result = clean_value(valid.iloc[-1])
        return float(result) if result is not None else None
    if len(close.dropna()) > window and close.iloc[-1] > close.iloc[0]:
        return 100.0
    if len(close.dropna()) > window and close.iloc[-1] < close.iloc[0]:
        return 0.0
    return None


def calculate_technicals(history: pd.DataFrame) -> dict[str, Any]:
    close = history["Close"].dropna()
    if close.empty:
        raise RuntimeError("Missing market data: close prices are unavailable.")

    latest_close = clean_value(close.iloc[-1])
    previous_close = clean_value(close.iloc[-2]) if len(close) > 1 else None
    first_close = clean_value(close.iloc[0])
    returns = close.pct_change().dropna()
    sma_20 = close.rolling(20).mean().dropna()
    sma_50 = close.rolling(50).mean().dropna()

    return {
        "moving_average_20d": clean_value(sma_20.iloc[-1]) if not sma_20.empty else None,
        "moving_average_50d": clean_value(sma_50.iloc[-1]) if not sma_50.empty else None,
        "rsi_14": compute_rsi(close),
        "one_day_return_pct": pct_change(latest_close, previous_close),
        "period_return_pct": pct_change(latest_close, first_close),
        "volatility_20d_pct": clean_value(returns.tail(20).std() * np.sqrt(252) * 100)
        if len(returns) >= 2
        else None,
    }
