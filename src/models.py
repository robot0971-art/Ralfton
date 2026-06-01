"""Typed data containers for the memo pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class NewsItem:
    title: str
    publisher: str
    published_at: str
    link: str


@dataclass(frozen=True)
class ResearchData:
    ticker: str
    as_of: str
    price: dict[str, Any]
    technicals: dict[str, Any]
    financial_summary: dict[str, Any]
    analyst_summary: dict[str, Any]
    analyst_sections: dict[str, Any]
    news: list[NewsItem]
    warnings: list[str]

