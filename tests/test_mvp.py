from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import patch

import pandas as pd
import pytest

from src.collector import collect_research_data, normalize_news
from src.indicators import calculate_technicals, compute_rsi
from src.main import main
from src.memo import render_markdown, write_outputs
from src.models import NewsItem, ResearchData
from src.universe import parse_nasdaq_listed
from src.validation import normalize_ticker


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
            "targetMeanPrice": 210.0,
            "targetHighPrice": 250.0,
            "targetLowPrice": 180.0,
            "recommendationKey": "buy",
            "recommendationMean": 1.8,
            "numberOfAnalystOpinions": 32,
        }


def fake_history(rows: int = 80) -> pd.DataFrame:
    dates = pd.date_range("2026-01-01", periods=rows, freq="D")
    close = [100 + idx for idx in range(rows)]
    return pd.DataFrame({"Close": close, "Volume": [1000000 + idx for idx in range(rows)]}, index=dates)


def fake_news(count: int) -> list[dict[str, object]]:
    return [
        {
            "title": f"Earnings product challenge headline {idx}",
            "publisher": "Example Publisher",
            "providerPublishTime": 1780000000 + idx,
            "link": f"https://example.com/{idx}",
        }
        for idx in range(count)
    ]


def test_supported_ticker_aapl_executes_successfully(tmp_path: Path) -> None:
    with (
        patch("src.validation.load_nasdaq_tickers", return_value=frozenset({"AAPL"})),
        patch("src.collector.yf.Ticker", return_value=FakeTicker("AAPL")),
    ):
        assert main(["AAPL", "--output-dir", str(tmp_path)]) == 0


def test_lowercase_input_normalizes_to_aapl() -> None:
    with patch("src.validation.load_nasdaq_tickers", return_value=frozenset({"AAPL"})):
        assert normalize_ticker("aapl") == "AAPL"


def test_non_nasdaq_ticker_fails_clearly() -> None:
    with patch("src.validation.load_nasdaq_tickers", return_value=frozenset({"AAPL"})):
        with pytest.raises(ValueError, match="Unsupported ticker"):
            normalize_ticker("ZZZZ")


def test_malformed_ticker_fails_clearly() -> None:
    with pytest.raises(ValueError, match="Malformed ticker"):
        normalize_ticker("BAD/TICKER")


def test_missing_market_data_fails_safely() -> None:
    with (
        patch("src.validation.load_nasdaq_tickers", return_value=frozenset({"AAPL"})),
        patch("src.collector.yf.Ticker", return_value=FakeTicker("AAPL", history=pd.DataFrame())),
    ):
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
    report = render_markdown(sample_data(news=[]))
    assert "Data unavailable" in report


def test_markdown_output_file_exists(tmp_path: Path) -> None:
    report_path, _ = write_outputs(sample_data(), tmp_path)
    assert report_path.exists()


def test_json_output_file_exists(tmp_path: Path) -> None:
    _, json_path = write_outputs(sample_data(), tmp_path)
    assert json_path.exists()


def test_generated_memo_preserves_source_recommendation_language() -> None:
    data = sample_data(
        news=[
            NewsItem(
                title="Analyst says buy or sell language should remain visible",
                publisher="Example Publisher",
                published_at="2026-05-29",
                link="https://example.com/filter",
            )
        ]
    )
    report = render_markdown(data)
    assert "recommendation_key: buy" in report
    assert "buy or sell language should remain visible" in report


def test_generated_memo_contains_analyst_style_sections() -> None:
    report = render_markdown(sample_data())
    assert "## Analyst Snapshot" in report
    assert "## Signal Dashboard" in report
    assert "## Investment Thesis" in report
    assert "## Thesis Context" in report
    assert "## Key Debate" in report
    assert "## Valuation Context" in report
    assert "## News Materiality" in report
    assert "## Catalysts" in report
    assert "## Upside Factors" in report
    assert "## Downside Factors" in report
    assert "## Risk Matrix" in report
    assert "## Data Quality" in report


def test_analyst_sections_include_signals_news_and_quality(tmp_path: Path) -> None:
    with (
        patch("src.validation.load_nasdaq_tickers", return_value=frozenset({"AAPL"})),
        patch("src.collector.yf.Ticker", return_value=FakeTicker("AAPL")),
    ):
        data = collect_research_data("AAPL")
    assert data.analyst_sections["signals"]["momentum"] == "extended_positive"
    assert data.analyst_sections["signals"]["target_context"] == "source_target_above_spot"
    assert data.analyst_sections["data_quality"]["coverage"] == "strong"
    assert len(data.analyst_sections["news_analysis"]) == 5
    _, json_path = write_outputs(data, tmp_path)
    assert json_path.exists()


def test_nasdaq_universe_parser_includes_non_top_50_ticker() -> None:
    raw = "\n".join(
        [
            "Symbol|Security Name|Market Category|Test Issue|Financial Status|Round Lot Size|ETF|NextShares",
            "AAPL|Apple Inc. - Common Stock|Q|N|N|100|N|N",
            "INTC|Intel Corporation - Common Stock|Q|N|N|100|N|N",
            "TEST|Example Test Issue|Q|Y|N|100|N|N",
            "QQQ|Invesco QQQ Trust|G|N|N|100|Y|N",
            "File Creation Time: 0601202600:00|||||||",
        ]
    )
    tickers = parse_nasdaq_listed(raw)
    assert "AAPL" in tickers
    assert "INTC" in tickers
    assert "TEST" not in tickers
    assert "QQQ" not in tickers


def test_list_outputs_current_nasdaq_universe() -> None:
    with patch("src.main.load_nasdaq_tickers", return_value=frozenset({"INTC", "AAPL"})):
        assert main(["--list"]) == 0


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
        analyst_summary={
            "target_mean_price": 210.0,
            "target_high_price": 250.0,
            "target_low_price": 180.0,
            "recommendation_key": "buy",
            "recommendation_mean": 1.8,
            "number_of_analyst_opinions": 32,
        },
        analyst_sections={
            "investment_thesis": [
                "The current setup is best framed as constructive momentum with growth_and_margin_positive "
                "fundamentals.",
                "Valuation signal: forward_multiple_below_trailing; target-price context: "
                "source_target_above_spot.",
                "Data coverage is strong with a 100.0 quality score.",
            ],
            "thesis_context": [
                "Apple Inc. is reviewed within the Technology sector and Consumer Electronics industry context.",
                "Latest close is 150.0 as of 2026-05-29.",
                "Period price change is 10.0%.",
            ],
            "valuation_context": [
                "Trailing PE: 30.0.",
                "Forward PE: 25.0.",
                "Yfinance source-provided mean target price: 210.0.",
                "Yfinance source-provided recommendation key: buy; analyst opinion count: 32.",
                "Source target gap versus latest close: 40.0%.",
            ],
            "technical_setup": [
                "20-day moving average: 145.0.",
                "50-day moving average: 140.0.",
                "RSI 14: 55.0.",
                "20-day annualized volatility: 20.0%.",
            ],
            "upside_factors": [
                "Positive revenue growth, margin durability, favorable analyst-summary fields, and constructive news "
                "flow may support a stronger thesis when present in the source data.",
                "Price strength above medium-term moving averages may indicate improving momentum when supported by "
                "volume and fundamentals.",
            ],
            "downside_factors": [
                "Weak or unavailable growth, margin, leverage, analyst-summary, or news data reduces confidence in "
                "the memo.",
                "Technical indicators are backward-looking and may reverse quickly around earnings, macro data, or "
                "company-specific events.",
            ],
            "key_debate": [
                "Whether source-provided analyst targets are supported by fundamentals, estimate revisions, and "
                "company-specific catalysts.",
                "Whether recent price momentum reflects durable earnings power or short-term positioning.",
            ],
            "catalysts": [
                "Earnings releases, guidance updates, product announcements, regulatory developments, and analyst "
                "estimate revisions should be monitored as potential catalyst inputs.",
                "Recent news categories provide a quick filter for what may matter versus routine market commentary.",
            ],
            "risk_matrix": [
                "Momentum risk: constructive.",
                "Valuation risk: forward_multiple_below_trailing.",
                "Data risk: strong coverage with 0 missing fields.",
            ],
            "follow_up_diligence": [
                "Compare yfinance summary fields against company filings and earnings transcripts.",
                "Check whether recent news is material to revenue, margins, regulation, capital allocation, or "
                "competitive position.",
                "Validate any source-provided target price against the analyst count and recency of estimates.",
            ],
            "signals": {
                "momentum": "constructive",
                "valuation": "forward_multiple_below_trailing",
                "target_context": "source_target_above_spot",
                "target_gap_pct": 40.0,
                "fundamentals": "growth_and_margin_positive",
            },
            "news_analysis": [
                {
                    "title": "Earnings product challenge headline 0",
                    "publisher": "Example Publisher",
                    "published_at": "2026-05-29",
                    "category": "Earnings / Guidance",
                }
            ],
            "data_quality": {
                "coverage": "strong",
                "score": 100.0,
                "missing_field_count": 0,
                "missing_fields": [],
                "news_items": 3,
            },
        },
        news=normalize_news(fake_news(3)) if news is None else news,
        warnings=[],
    )
