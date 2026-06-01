"""yfinance collection layer."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, cast

import yfinance as yf

from src.analysis import build_analyst_sections
from src.constants import DATA_UNAVAILABLE
from src.indicators import calculate_technicals, clean_value, pct_change
from src.models import NewsItem, ResearchData
from src.validation import normalize_ticker

SUMMARY_FIELDS = {
    "marketCap": "market_cap",
    "trailingPE": "trailing_pe",
    "forwardPE": "forward_pe",
    "revenueGrowth": "revenue_growth",
    "profitMargins": "profit_margin",
    "debtToEquity": "debt_to_equity",
    "shortName": "company_name",
    "sector": "sector",
    "industry": "industry",
}

ANALYST_FIELDS = {
    "targetMeanPrice": "target_mean_price",
    "targetHighPrice": "target_high_price",
    "targetLowPrice": "target_low_price",
    "recommendationKey": "recommendation_key",
    "recommendationMean": "recommendation_mean",
    "numberOfAnalystOpinions": "number_of_analyst_opinions",
}


def unavailable(value: Any) -> Any:
    cleaned = clean_value(value)
    return DATA_UNAVAILABLE if cleaned is None else cleaned


def normalize_news(raw_news: list[dict[str, Any]]) -> list[NewsItem]:
    items: list[NewsItem] = []
    for raw in raw_news[:5]:
        content_raw = raw.get("content")
        content = cast(dict[str, Any], content_raw if isinstance(content_raw, dict) else {})
        provider_raw = content.get("provider")
        provider = cast(dict[str, Any], provider_raw if isinstance(provider_raw, dict) else {})
        canonical_url_raw = content.get("canonicalUrl")
        canonical_url = cast(
            dict[str, Any],
            canonical_url_raw if isinstance(canonical_url_raw, dict) else {},
        )
        click_url_raw = content.get("clickThroughUrl")
        click_url = cast(dict[str, Any], click_url_raw if isinstance(click_url_raw, dict) else {})
        published = raw.get("providerPublishTime")
        published_at = DATA_UNAVAILABLE
        if published:
            published_at = datetime.fromtimestamp(published, tz=timezone.utc).date().isoformat()
        elif content.get("pubDate"):
            published_at = str(content["pubDate"])[:10]
        items.append(
            NewsItem(
                title=str(raw.get("title") or content.get("title") or DATA_UNAVAILABLE),
                publisher=str(raw.get("publisher") or provider.get("displayName") or DATA_UNAVAILABLE),
                published_at=published_at,
                link=str(
                    raw.get("link")
                    or canonical_url.get("url")
                    or click_url.get("url")
                    or DATA_UNAVAILABLE
                ),
            )
        )
    return items


def collect_research_data(ticker: str, period: str = "1y") -> ResearchData:
    normalized = normalize_ticker(ticker)
    warnings: list[str] = []
    stock = yf.Ticker(normalized)

    try:
        history = stock.history(period=period, interval="1d", auto_adjust=False)
    except Exception as exc:
        raise RuntimeError(f"Network failure while retrieving market data for {normalized}: {exc}") from exc
    if history.empty or "Close" not in history:
        raise RuntimeError(f"Missing market data for {normalized}.")

    close = history["Close"].dropna()
    if close.empty:
        raise RuntimeError(f"Missing market data for {normalized}.")

    try:
        info = stock.get_info()
    except Exception as exc:
        warnings.append(f"Financial summary unavailable: {exc}")
        info = {}

    try:
        raw_news = stock.news or []
    except Exception as exc:
        warnings.append(f"News unavailable: {exc}")
        raw_news = []
    news = normalize_news(raw_news)
    if len(news) < 3:
        warnings.append("Fewer than 3 recent news items were available from yfinance.")

    latest_close = clean_value(close.iloc[-1])
    previous_close = clean_value(close.iloc[-2]) if len(close) > 1 else None
    first_close = clean_value(close.iloc[0])

    latest_volume = None
    if "Volume" in history and not history["Volume"].dropna().empty:
        latest_volume = history["Volume"].dropna().iloc[-1]

    financial_summary = {
        output_key: unavailable(info.get(input_key))
        for input_key, output_key in SUMMARY_FIELDS.items()
    }
    analyst_summary = {
        output_key: unavailable(info.get(input_key))
        for input_key, output_key in ANALYST_FIELDS.items()
    }

    price = {
        "latest_date": history.index[-1].date().isoformat(),
        "latest_close": unavailable(latest_close),
        "previous_close": unavailable(previous_close),
        "one_day_change_pct": unavailable(pct_change(latest_close, previous_close)),
        "period_change_pct": unavailable(pct_change(latest_close, first_close)),
        "volume": unavailable(latest_volume),
    }
    technicals = {key: unavailable(value) for key, value in calculate_technicals(history).items()}

    return ResearchData(
        ticker=normalized,
        as_of=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        price=price,
        technicals=technicals,
        financial_summary=financial_summary,
        analyst_summary=analyst_summary,
        analyst_sections=build_analyst_sections(price, technicals, financial_summary, analyst_summary, news),
        news=news,
        warnings=warnings,
    )
