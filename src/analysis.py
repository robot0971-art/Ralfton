"""Analyst-style interpretation helpers built from collected yfinance fields."""

from __future__ import annotations

from typing import Any

from src.constants import DATA_UNAVAILABLE
from src.models import NewsItem


def _fmt(value: Any) -> str:
    return str(value) if value != DATA_UNAVAILABLE else DATA_UNAVAILABLE


def _number(value: Any) -> float | None:
    if value == DATA_UNAVAILABLE or value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _classify_news(title: str) -> str:
    lowered = title.lower()
    categories = (
        ("Earnings / Guidance", ("earnings", "guidance", "revenue", "profit", "margin", "quarter")),
        ("Product / Technology", ("launch", "product", "ai", "chip", "software", "device", "technology")),
        ("Regulatory / Legal", ("regulatory", "lawsuit", "court", "antitrust", "probe", "ban")),
        ("Macro / Rates", ("fed", "rates", "inflation", "tariff", "macro", "economy")),
        ("Competitive", ("rival", "competition", "challenge", "market share", "compete")),
        ("Capital Allocation", ("buyback", "dividend", "debt", "offering", "ipo", "capital")),
    )
    for category, keywords in categories:
        if any(keyword in lowered for keyword in keywords):
            return category
    return "Noise / Low Relevance"


def _target_gap_pct(latest_close: float | None, target_mean: float | None) -> float | None:
    if latest_close is None or target_mean is None or latest_close == 0:
        return None
    return round(((target_mean - latest_close) / latest_close) * 100, 4)


def _label(value: Any) -> str:
    labels = {
        "insufficient_data": "insufficient data",
        "extended_positive": "extended positive",
        "constructive": "constructive",
        "weakening": "weakening",
        "oversold": "oversold",
        "mixed": "mixed",
        "source_target_above_spot": "source target above spot",
        "source_target_below_spot": "source target below spot",
        "source_target_near_spot": "source target near spot",
        "unavailable": "unavailable",
        "forward_multiple_below_trailing": "forward multiple below trailing multiple",
        "forward_multiple_above_trailing": "forward multiple above trailing multiple",
        "flat_multiple_profile": "flat multiple profile",
        "growth_and_margin_positive": "positive growth and margin profile",
        "growth_pressure": "growth pressure",
    }
    return labels.get(str(value), str(value).replace("_", " "))


def _build_signals(
    price: dict[str, Any],
    technicals: dict[str, Any],
    financial_summary: dict[str, Any],
    analyst_summary: dict[str, Any],
) -> dict[str, Any]:
    latest_close = _number(price.get("latest_close"))
    ma20 = _number(technicals.get("moving_average_20d"))
    ma50 = _number(technicals.get("moving_average_50d"))
    rsi = _number(technicals.get("rsi_14"))
    target_mean = _number(analyst_summary.get("target_mean_price"))
    revenue_growth = _number(financial_summary.get("revenue_growth"))
    profit_margin = _number(financial_summary.get("profit_margin"))
    trailing_pe = _number(financial_summary.get("trailing_pe"))
    forward_pe = _number(financial_summary.get("forward_pe"))

    trend_is_positive = (
        latest_close > ma20 > ma50
        if latest_close is not None and ma20 is not None and ma50 is not None
        else False
    )
    above_moving_averages = (
        latest_close > ma20 and latest_close > ma50
        if latest_close is not None and ma20 is not None and ma50 is not None
        else False
    )
    below_moving_averages = (
        latest_close < ma20 and latest_close < ma50
        if latest_close is not None and ma20 is not None and ma50 is not None
        else False
    )

    if rsi is None:
        momentum = "insufficient_data"
    elif rsi >= 70 and trend_is_positive:
        momentum = "extended_positive"
    elif above_moving_averages:
        momentum = "constructive"
    elif below_moving_averages:
        momentum = "weakening"
    elif rsi <= 30:
        momentum = "oversold"
    else:
        momentum = "mixed"

    target_gap = _target_gap_pct(latest_close, target_mean)
    if target_gap is None:
        target_context = "unavailable"
    elif target_gap >= 10:
        target_context = "source_target_above_spot"
    elif target_gap <= -10:
        target_context = "source_target_below_spot"
    else:
        target_context = "source_target_near_spot"

    if trailing_pe is None or forward_pe is None:
        valuation = "insufficient_data"
    elif forward_pe < trailing_pe:
        valuation = "forward_multiple_below_trailing"
    elif forward_pe > trailing_pe:
        valuation = "forward_multiple_above_trailing"
    else:
        valuation = "flat_multiple_profile"

    if revenue_growth is None and profit_margin is None:
        fundamentals = "insufficient_data"
    elif (revenue_growth or 0) > 0 and (profit_margin or 0) > 0:
        fundamentals = "growth_and_margin_positive"
    elif (revenue_growth or 0) <= 0:
        fundamentals = "growth_pressure"
    else:
        fundamentals = "mixed"

    return {
        "momentum": momentum,
        "valuation": valuation,
        "target_context": target_context,
        "target_gap_pct": target_gap if target_gap is not None else DATA_UNAVAILABLE,
        "fundamentals": fundamentals,
    }


def _build_news_analysis(news: list[NewsItem]) -> list[dict[str, str]]:
    return [
        {
            "title": item.title,
            "publisher": item.publisher,
            "published_at": item.published_at,
            "category": _classify_news(item.title),
        }
        for item in news[:5]
    ]


def _build_data_quality(
    price: dict[str, Any],
    technicals: dict[str, Any],
    financial_summary: dict[str, Any],
    analyst_summary: dict[str, Any],
    news: list[NewsItem],
) -> dict[str, Any]:
    groups = {
        "price": price,
        "technicals": technicals,
        "financial_summary": financial_summary,
        "analyst_summary": analyst_summary,
    }
    missing_fields = [
        f"{group}.{key}"
        for group, mapping in groups.items()
        for key, value in mapping.items()
        if value == DATA_UNAVAILABLE
    ]
    total_fields = sum(len(mapping) for mapping in groups.values())
    available_fields = total_fields - len(missing_fields)
    score = round((available_fields / total_fields) * 100, 1) if total_fields else 0.0
    coverage = "strong" if score >= 85 and len(news) >= 3 else "partial" if score >= 60 else "limited"
    return {
        "coverage": coverage,
        "score": score,
        "missing_field_count": len(missing_fields),
        "missing_fields": missing_fields,
        "news_items": len(news),
    }


def build_analyst_sections(
    price: dict[str, Any],
    technicals: dict[str, Any],
    financial_summary: dict[str, Any],
    analyst_summary: dict[str, Any],
    news: list[NewsItem],
) -> dict[str, Any]:
    """Create deterministic analyst-style sections without inventing estimates."""
    company = _fmt(financial_summary.get("company_name", DATA_UNAVAILABLE))
    sector = _fmt(financial_summary.get("sector", DATA_UNAVAILABLE))
    industry = _fmt(financial_summary.get("industry", DATA_UNAVAILABLE))
    recommendation = _fmt(analyst_summary.get("recommendation_key", DATA_UNAVAILABLE))
    target = _fmt(analyst_summary.get("target_mean_price", DATA_UNAVAILABLE))
    opinion_count = _fmt(analyst_summary.get("number_of_analyst_opinions", DATA_UNAVAILABLE))
    signals = _build_signals(price, technicals, financial_summary, analyst_summary)
    news_analysis = _build_news_analysis(news)
    data_quality = _build_data_quality(price, technicals, financial_summary, analyst_summary, news)

    return {
        "investment_thesis": [
            f"The current setup is best framed as {_label(signals['momentum'])} momentum with "
            f"{_label(signals['fundamentals'])}.",
            f"Valuation signal: {_label(signals['valuation'])}; target-price context: "
            f"{_label(signals['target_context'])}.",
            f"Data coverage is {data_quality['coverage']} with a {data_quality['score']} quality score.",
        ],
        "thesis_context": [
            f"{company} is reviewed within the {sector} sector and {industry} industry context.",
            f"Latest close is {_fmt(price.get('latest_close', DATA_UNAVAILABLE))} as of "
            f"{_fmt(price.get('latest_date', DATA_UNAVAILABLE))}.",
            f"Period price change is {_fmt(price.get('period_change_pct', DATA_UNAVAILABLE))}%.",
        ],
        "valuation_context": [
            f"Trailing PE: {_fmt(financial_summary.get('trailing_pe', DATA_UNAVAILABLE))}.",
            f"Forward PE: {_fmt(financial_summary.get('forward_pe', DATA_UNAVAILABLE))}.",
            f"Yfinance source-provided mean target price: {target}.",
            f"Yfinance source-provided recommendation key: {recommendation}; "
            f"analyst opinion count: {opinion_count}.",
            f"Source target gap versus latest close: {_fmt(signals['target_gap_pct'])}%.",
        ],
        "technical_setup": [
            f"20-day moving average: {_fmt(technicals.get('moving_average_20d', DATA_UNAVAILABLE))}.",
            f"50-day moving average: {_fmt(technicals.get('moving_average_50d', DATA_UNAVAILABLE))}.",
            f"RSI 14: {_fmt(technicals.get('rsi_14', DATA_UNAVAILABLE))}.",
            f"20-day annualized volatility: {_fmt(technicals.get('volatility_20d_pct', DATA_UNAVAILABLE))}%.",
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
            f"Momentum risk: {_label(signals['momentum'])}.",
            f"Valuation risk: {_label(signals['valuation'])}.",
            f"Data risk: {data_quality['coverage']} coverage with "
            f"{data_quality['missing_field_count']} missing fields.",
        ],
        "follow_up_diligence": [
            "Compare yfinance summary fields against company filings and earnings transcripts.",
            "Check whether recent news is material to revenue, margins, regulation, capital allocation, or "
            "competitive position.",
            "Validate any source-provided target price against the analyst count and recency of estimates.",
        ],
        "signals": signals,
        "news_analysis": news_analysis,
        "data_quality": data_quality,
    }
