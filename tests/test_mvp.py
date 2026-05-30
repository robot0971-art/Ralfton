from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import patch

import pandas as pd
import pytest

from src.collector import collect_research_data, normalize_news
from src.constants import SUPPORTED_TICKERS
from src.indicators import calculate_technicals, compute_rsi
from src.main import main
from src.memo import render_markdown, write_outputs
from src.models import NewsItem, ResearchData
from src.validation import find_forbidden_terms, normalize_ticker


class FakeTicker:
    def __init__(
        self,
        ticker: str,
        history: pd.DataFrame | None = None,
        news: list[dict[str, Any]] | None = None,
    ) -> None:
        self.ticker = ticker
        self._history = history if history is not None else fake_history()
        self.news = news if news is not None else fake_news(5)

    def history(self, **_: object) -> pd.DataFrame:
        return self._history

    def get_info(self) -> dict[str, object]:
        return {
            "shortName": "Apple Inc.",
            "sector": "Technology",
            "industry": "Consumer Electronics",
            "marketCap": 3000000000000,
            "trailingPE": 30.0,
            "forwardPE": 25.0,
            "revenueGrowth": 0.05,
            "profitMargins": 0.25,
            "debtToEquity": 150.0,
        }


def fake_history(rows: int = 80) -> pd.DataFrame:
    dates = pd.date_range("2026-01-01", periods=rows, freq="D")
    close = [100 + idx for idx in range(rows)]
    return pd.DataFrame({"Close": close, "Volume": [1000000 + idx for idx in range(rows)]}, index=dates)


def fake_news(count: int) -> list[dict[str, object]]:
    return [
        {
            "title": f"Example headline {idx}",
            "publisher": "Example Publisher",
            "providerPublishTime": 1780000000 + idx,
            "link": f"https://example.com/{idx}",
        }
        for idx in range(count)
    ]


def test_supported_ticker_aapl_executes_successfully(tmp_path: Path) -> None:
    with patch("src.collector.yf.Ticker", return_value=FakeTicker("AAPL")):
        assert main(["AAPL", "--output-dir", str(tmp_path)]) == 0


def test_lowercase_input_normalizes_to_aapl() -> None:
    assert normalize_ticker("aapl") == "AAPL"


def test_unsupported_ticker_fails_clearly() -> None:
    with pytest.raises(ValueError, match="Unsupported ticker"):
        normalize_ticker("ZZZZ")


def test_missing_market_data_fails_safely() -> None:
    with patch("src.collector.yf.Ticker", return_value=FakeTicker("AAPL", history=pd.DataFrame())):
        with pytest.raises(RuntimeError, match="Missing market data"):
            collect_research_data("AAPL")


def test_technical_indicators_produce_numeric_outputs() -> None:
    technicals = calculate_technicals(fake_history())
    assert isinstance(technicals["moving_average_20d"], float)
    assert isinstance(technicals["moving_average_50d"], float)
    assert isinstance(technicals["period_return_pct"], float)
    assert isinstance(technicals["volatility_20d_pct"], float)


def test_rsi_remains_within_zero_to_one_hundred() -> None:
    rsi = compute_rsi(pd.Series(range(1, 40)))
    assert rsi is not None
    assert 0 <= rsi <= 100


def test_news_count_limited_to_three_to_five() -> None:
    normalized = normalize_news(fake_news(8))
    assert 3 <= len(normalized) <= 5


def test_report_still_generates_without_news() -> None:
    data = sample_data(news=[])
    report = render_markdown(data)
    assert "데이터 없음" in report


def test_markdown_output_file_exists(tmp_path: Path) -> None:
    report_path, _ = write_outputs(sample_data(), tmp_path)
    assert report_path.exists()


def test_json_output_file_exists(tmp_path: Path) -> None:
    _, json_path = write_outputs(sample_data(), tmp_path)
    assert json_path.exists()


def test_generated_memo_contains_no_forbidden_recommendation_language() -> None:
    data = sample_data(
        news=[
            NewsItem(
                title="Analyst says buy or sell language should be filtered",
                publisher="Example Publisher",
                published_at="2026-05-29",
                link="https://example.com/filter",
            )
        ]
    )
    report = render_markdown(data)
    assert find_forbidden_terms(report.replace("이 메모는 투자 추천이 아니며", "")) == []


def test_supported_universe_is_exact_fixed_whitelist() -> None:
    assert len(SUPPORTED_TICKERS) == 50
    assert SUPPORTED_TICKERS[0] == "AAPL"
    assert SUPPORTED_TICKERS[-1] == "TEAM"


def sample_data(news: list[NewsItem] | None = None) -> ResearchData:
    return ResearchData(
        ticker="AAPL",
        as_of="2026-05-30T00:00:00+00:00",
        price={
            "latest_date": "2026-05-29",
            "latest_close": 150.0,
            "previous_close": 149.0,
            "one_day_change_pct": 0.6711,
            "period_change_pct": 10.0,
            "volume": 1000000,
        },
        technicals={
            "moving_average_20d": 145.0,
            "moving_average_50d": 140.0,
            "rsi_14": 55.0,
            "one_day_return_pct": 0.6711,
            "period_return_pct": 10.0,
            "volatility_20d_pct": 20.0,
        },
        financial_summary={
            "company_name": "Apple Inc.",
            "sector": "Technology",
            "industry": "Consumer Electronics",
            "market_cap": 3000000000000,
            "trailing_pe": 30.0,
            "forward_pe": 25.0,
            "revenue_growth": 0.05,
            "profit_margin": 0.25,
            "debt_to_equity": 150.0,
        },
        news=normalize_news(fake_news(3)) if news is None else news,
        warnings=[],
    )
