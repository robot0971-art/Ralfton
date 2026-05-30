"""Validation and guardrails."""

from __future__ import annotations

import re

from src.constants import FORBIDDEN_TERMS, SUPPORTED_TICKERS


def normalize_ticker(ticker: str) -> str:
    normalized = ticker.strip().upper()
    if normalized not in SUPPORTED_TICKERS:
        raise ValueError(f"Unsupported ticker '{ticker}'. Use one of the fixed MVP whitelist tickers.")
    return normalized


def find_forbidden_terms(text: str) -> list[str]:
    found: list[str] = []
    lowered = text.lower()
    for term in FORBIDDEN_TERMS:
        if not term.isascii():
            if term in text:
                found.append(term)
            continue
        pattern = r"\b" + re.escape(term).replace(r"\ ", r"\s+") + r"\b"
        if re.search(pattern, lowered, flags=re.IGNORECASE):
            found.append(term)
    return found


def assert_no_forbidden_terms(text: str) -> None:
    found = find_forbidden_terms(text)
    if found:
        raise ValueError(f"Generated memo contains forbidden language: {', '.join(found)}")


def redact_forbidden_terms(text: str) -> str:
    redacted = text
    for term in FORBIDDEN_TERMS:
        if not term.isascii():
            redacted = redacted.replace(term, "restricted term")
            continue
        pattern = r"\b" + re.escape(term).replace(r"\ ", r"\s+") + r"\b"
        redacted = re.sub(pattern, "restricted term", redacted, flags=re.IGNORECASE)
    return redacted
