"""Markdown and JSON artifact generation."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from src.constants import DATA_UNAVAILABLE, MANDATORY_DISCLAIMER
from src.models import ResearchData


def _line_items(mapping: dict[str, Any]) -> list[str]:
    return [f"- {key}: {value}" for key, value in mapping.items()]


def _display(value: Any) -> str:
    return str(value).replace("_", " ") if isinstance(value, str) else str(value)


def _signal_items(mapping: dict[str, Any]) -> list[str]:
    return [f"- {key}: {_display(value)}" for key, value in mapping.items()]


def _bullet_items(items: list[Any]) -> list[str]:
    return [f"- {item}" for item in items] if items else [f"- {DATA_UNAVAILABLE}"]


def _news_analysis_items(items: list[dict[str, Any]]) -> list[str]:
    if not items:
        return [f"- {DATA_UNAVAILABLE}"]
    return [
        f"- {item.get('published_at', DATA_UNAVAILABLE)} | "
        f"{item.get('category', DATA_UNAVAILABLE)} | "
        f"{item.get('publisher', DATA_UNAVAILABLE)} | "
        f"{item.get('title', DATA_UNAVAILABLE)}"
        for item in items
    ]


def render_markdown(data: ResearchData) -> str:
    summary = data.financial_summary
    company = summary.get("company_name", DATA_UNAVAILABLE)
    news_lines = [f"- {DATA_UNAVAILABLE}"]
    if data.news:
        news_lines = [
            f"- {item.published_at} | {item.publisher} | {item.title} | {item.link}"
            for item in data.news[:5]
        ]

    lines = [
        f"# {data.ticker} Research Memo",
        "",
        "Purpose: analyst-style public-data research support.",
        "",
        "## Company Summary",
        f"- Ticker: {data.ticker}",
        f"- Company: {company}",
        f"- Sector: {summary.get('sector', DATA_UNAVAILABLE)}",
        f"- Industry: {summary.get('industry', DATA_UNAVAILABLE)}",
        "",
        "## Analyst Snapshot",
        *_line_items(data.analyst_summary),
        "",
        "## Signal Dashboard",
        *_signal_items(data.analyst_sections.get("signals", {})),
        "",
        "## Investment Thesis",
        *_bullet_items(data.analyst_sections.get("investment_thesis", [])),
        "",
        "## Thesis Context",
        *_bullet_items(data.analyst_sections.get("thesis_context", [])),
        "",
        "## Key Debate",
        *_bullet_items(data.analyst_sections.get("key_debate", [])),
        "",
        "## Valuation Context",
        *_bullet_items(data.analyst_sections.get("valuation_context", [])),
        "",
        "## Price Action",
        *_line_items(data.price),
        "",
        "## Technical Setup",
        *_bullet_items(data.analyst_sections.get("technical_setup", [])),
        "",
        "## Technical Indicators",
        *_line_items(data.technicals),
        "",
        "## Financial Summary",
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
        "## Recent News",
        *news_lines,
        "",
        "## News Materiality",
        *_news_analysis_items(data.analyst_sections.get("news_analysis", [])),
        "",
        "## Catalysts",
        *_bullet_items(data.analyst_sections.get("catalysts", [])),
        "",
        "## Upside Factors",
        *_bullet_items(data.analyst_sections.get("upside_factors", [])),
        "",
        "## Downside Factors",
        *_bullet_items(data.analyst_sections.get("downside_factors", [])),
        "",
        "## Risk Matrix",
        *_bullet_items(data.analyst_sections.get("risk_matrix", [])),
        "",
        "## Data Quality",
        *_line_items(data.analyst_sections.get("data_quality", {})),
        "",
        "## Follow-Up Diligence",
        *_bullet_items(data.analyst_sections.get("follow_up_diligence", [])),
        "",
        "## Disclaimer",
        MANDATORY_DISCLAIMER,
    ]
    if data.warnings:
        lines.extend(["", "## Data Warnings", *[f"- {warning}" for warning in data.warnings]])
    markdown = "\n".join(lines) + "\n"
    return markdown


def write_outputs(data: ResearchData, output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / f"{data.ticker}_report.md"
    json_path = output_dir / f"{data.ticker}_data.json"
    report_path.write_text(render_markdown(data), encoding="utf-8")
    json_path.write_text(json.dumps(asdict(data), indent=2, ensure_ascii=False), encoding="utf-8")
    return report_path, json_path
