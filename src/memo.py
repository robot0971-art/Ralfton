"""Markdown and JSON artifact generation."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from src.constants import DATA_UNAVAILABLE, MANDATORY_DISCLAIMER
from src.models import ResearchData
from src.validation import assert_no_forbidden_terms, redact_forbidden_terms


def _line_items(mapping: dict[str, Any]) -> list[str]:
    return [redact_forbidden_terms(f"- {key}: {value}") for key, value in mapping.items()]


def render_markdown(data: ResearchData) -> str:
    summary = data.financial_summary
    company = summary.get("company_name", DATA_UNAVAILABLE)
    news_lines = [f"- {DATA_UNAVAILABLE}"]
    if data.news:
        news_lines = [
            redact_forbidden_terms(f"- {item.published_at} | {item.publisher} | {item.title} | {item.link}")
            for item in data.news[:5]
        ]

    lines = [
        f"# {data.ticker} \ub9ac\uc11c\uce58 \uba54\ubaa8",
        "",
        "Purpose: information summary and risk-checking research assistance.",
        "",
        "## \uae30\uc5c5/\ud2f0\ucee4 \uc694\uc57d",
        f"- Ticker: {data.ticker}",
        f"- Company: {company}",
        f"- Sector: {summary.get('sector', DATA_UNAVAILABLE)}",
        f"- Industry: {summary.get('industry', DATA_UNAVAILABLE)}",
        "",
        "## \ucd5c\uadfc \uac00\uaca9 \ud750\ub984",
        *_line_items(data.price),
        "",
        "## \uae30\uc220\uc801 \uc9c0\ud45c \uc694\uc57d",
        *_line_items(data.technicals),
        "",
        "## \ud575\uc2ec \uc7ac\ubb34 \uc694\uc57d",
        *_line_items(
            {
                "market_cap": summary.get("market_cap", DATA_UNAVAILABLE),
                "trailing_pe": summary.get("trailing_pe", DATA_UNAVAILABLE),
                "forward_pe": summary.get("forward_pe", DATA_UNAVAILABLE),
                "revenue_growth": summary.get("revenue_growth", DATA_UNAVAILABLE),
                "profit_margin": summary.get("profit_margin", DATA_UNAVAILABLE),
                "debt_to_equity": summary.get("debt_to_equity", DATA_UNAVAILABLE),
            }
        ),
        "",
        "## \ucd5c\uadfc \ub274\uc2a4 \uc694\uc57d",
        *news_lines,
        "",
        "## \uc8fc\uc694 \ub9ac\uc2a4\ud06c",
        "- Data freshness depends on yfinance availability and source coverage.",
        "- Technical indicators are backward-looking and can change quickly.",
        "- Financial fields may be delayed, incomplete, or unavailable.",
        "",
        "## \ud655\uc778\ud574\uc57c \ud560 \ucd94\uac00 \uc9c8\ubb38",
        "- What business events explain the recent price and volume pattern?",
        "- Are reported margins and revenue growth consistent across filings?",
        "- Which news items are material versus routine market commentary?",
        "",
        "## \uba74\ucc45 \ubb38\uad6c",
        MANDATORY_DISCLAIMER,
    ]
    if data.warnings:
        lines.extend(["", "## Data Warnings", *[redact_forbidden_terms(f"- {warning}") for warning in data.warnings]])
    markdown = "\n".join(lines) + "\n"
    assert_no_forbidden_terms(markdown.replace(MANDATORY_DISCLAIMER, ""))
    return markdown


def write_outputs(data: ResearchData, output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / f"{data.ticker}_report.md"
    json_path = output_dir / f"{data.ticker}_data.json"
    report_path.write_text(render_markdown(data), encoding="utf-8")
    json_path.write_text(json.dumps(asdict(data), indent=2, ensure_ascii=False), encoding="utf-8")
    return report_path, json_path
